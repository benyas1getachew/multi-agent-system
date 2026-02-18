import sys

from mas.obs import bind_trace, new_trace_id
from mas.orchestrator import build_graph
from mas.trace import Trace


def main():
    task = " ".join(sys.argv[1:]).strip() or "what is apache iceberg"
    trace_id = bind_trace(new_trace_id())
    tr = Trace()
    graph = build_graph(trace=tr)
    result = graph.invoke({"task": task, "trace_id": trace_id})
    print(result.get("draft", "(no draft produced)"))
    print("\n--- trace ---")
    for s in tr.steps:
        print(f"{s.agent:9} {s.ms:7.1f}ms  in={s.tokens_in} out={s.tokens_out}")


if __name__ == "__main__":
    main()
