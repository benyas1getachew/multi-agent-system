import asyncio
import threading

from fastapi import FastAPI, HTTPException, WebSocket
from pydantic import BaseModel

from mas.jobs import JobStore
from mas.obs import bind_trace, get_logger, new_trace_id
from mas.orchestrator import build_graph
from mas.trace import Trace, instrument

log = get_logger(__name__)
app = FastAPI(title="multi-agent research assistant")
store = JobStore()

# graph is expensive-ish to build (instantiates the agents), so reuse one per
# process. note: agents carry sliding-window memory, so concurrent runs share
# it - acceptable for the demo, would need per-job graphs under real load.
_GRAPH = None


class SubmitBody(BaseModel):
    task: str


def _graph(trace):
    return build_graph(trace=trace)


def _run(job):
    job.status = "running"
    trace = Trace()
    tid = bind_trace(new_trace_id())
    try:
        graph = build_graph(trace=trace, on_step=lambda name: store.push_event(job.id, name))
        result = graph.invoke({"task": job.task, "trace_id": tid})
        job.result = result.get("draft", "")
        job.trace = [s.__dict__ for s in trace.steps]
        job.status = "done"
    except Exception as e:
        log.error("job_failed", job=job.id, err=str(e))
        job.error = str(e)
        job.status = "error"


@app.post("/submit")
def submit(body: SubmitBody):
    if not body.task.strip():
        raise HTTPException(status_code=400, detail="task is empty")
    job = store.create(body.task)
    threading.Thread(target=_run, args=(job,), daemon=True).start()
    return {"job_id": job.id}


@app.get("/status/{job_id}")
def status(job_id):
    job = store.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="unknown job")
    return {"id": job.id, "status": job.status, "events": job.events, "result": job.result}


@app.get("/trace/{job_id}")
def trace(job_id):
    job = store.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="unknown job")
    return {"id": job.id, "trace": job.trace}


@app.websocket("/ws/{job_id}")
async def ws(websocket: WebSocket, job_id):
    await websocket.accept()
    job = store.get(job_id)
    if job is None:
        await websocket.send_json({"error": "unknown job"})
        await websocket.close()
        return
    sent = 0
    idle = 0
    while job.status in ("queued", "running"):
        had_new = sent < len(job.events)
        while sent < len(job.events):
            await websocket.send_json({"event": job.events[sent]})
            sent += 1
        # a single agent can run for tens of seconds with no event in between.
        # without traffic the connection gets reaped by proxies / the browser,
        # so send a keepalive every ~5s of silence.
        if had_new:
            idle = 0
        else:
            idle += 1
            if idle >= 20:
                await websocket.send_json({"ping": True})
                idle = 0
        await asyncio.sleep(0.25)
    while sent < len(job.events):
        await websocket.send_json({"event": job.events[sent]})
        sent += 1
    await websocket.send_json({"status": job.status, "result": job.result})
    await websocket.close()
