import sys

from mas.orchestrator import build_graph


def main():
    task = " ".join(sys.argv[1:]).strip() or "what is apache iceberg"
    graph = build_graph()
    result = graph.invoke({"task": task})
    print(result.get("draft", "(no draft produced)"))


if __name__ == "__main__":
    main()
