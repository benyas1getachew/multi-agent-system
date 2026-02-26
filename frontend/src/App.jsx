import React, { useState } from "react";
import { submitTask, openProgress, fetchTrace } from "./api.js";
import Trace from "./Trace.jsx";

const STAGES = ["research", "analysis", "writer", "review"];

export default function App() {
  const [task, setTask] = useState("");
  const [events, setEvents] = useState([]);
  const [status, setStatus] = useState("idle");
  const [result, setResult] = useState("");
  const [steps, setSteps] = useState([]);

  async function run() {
    if (!task.trim()) return;
    setEvents([]);
    setResult("");
    setSteps([]);
    setStatus("running");
    try {
      const { job_id } = await submitTask(task);
      openProgress(job_id, {
        onEvent: (e) => setEvents((prev) => [...prev, e]),
        onDone: async (d) => {
          setStatus(d.status);
          setResult(d.result || "");
          setSteps(await fetchTrace(job_id));
        },
      });
    } catch (err) {
      setStatus("error");
      setResult(String(err.message));
    }
  }

  return (
    <div className="wrap">
      <h1>multi-agent research assistant</h1>
      <textarea
        value={task}
        placeholder="ask a data engineering question..."
        onChange={(e) => setTask(e.target.value)}
      />
      <button onClick={run} disabled={status === "running"}>
        {status === "running" ? "working..." : "run"}
      </button>

      <div className="stages">
        {STAGES.map((s) => (
          <span key={s} className={events.includes(s) ? "stage done" : "stage"}>
            {s}
          </span>
        ))}
      </div>

      {result && (
        <>
          <h3>report</h3>
          <pre className="result">{result}</pre>
        </>
      )}

      <Trace steps={steps} />
    </div>
  );
}
