import sys

from mas.obs import bind_trace, new_trace_id
from mas.orchestrator import build_graph


def main():
    task = " ".join(sys.argv[1:]).strip() or "what is apache iceberg"
    trace_id = bind_trace(new_trace_id())
    graph = build_graph()
    result = graph.invoke({"task": task, "trace_id": trace_id})
    print(result.get("draft", "(no draft produced)"))


if __name__ == "__main__":
    main()
