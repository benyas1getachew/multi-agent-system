# multi-agent-system

A small multi-agent setup that researches data engineering topics and writes up
the findings. Four agents hand work down a LangGraph state machine, backed by a
local Ollama model (mistral by default).

## the agents

The pipeline is a fixed handoff with one loop:

```
research -> analysis -> writer -> review --(approved)--> done
                          ^                 |
                          +----(revise)-----+
```

- **research** - gathers facts using two tools: a DuckDuckGo web search and a
  local sqlite knowledge base of data engineering notes. Runs a JSON tool loop
  (the model emits `{"tool": ..., "args": ...}`, we dispatch and feed the result
  back) rather than relying on the model's native tool-calling, which was flaky
  with local models.
- **analysis** - pulls the key insights, tradeoffs, and gaps out of the raw
  findings.
- **writer** - turns the analysis into a short structured report.
- **review** - checks the report for vague claims and missing references. If it's
  not satisfied it sends the draft back to the writer. There's a hard cap on
  revisions so a picky reviewer can't loop forever.

State is a `TypedDict` that accumulates `findings`, `insights`, `draft`,
`review`, and `approved` as it flows through the graph. Routing after review is a
conditional edge (`mas/routing.py`).

## tools

Lives in `mas/tools/`. Each tool is registered in a small registry and described
to the model as JSON:

- `web_search` - DuckDuckGo, with backoff and user-agent rotation (it throttles).
- `kb_query` - sqlite lookup over the seeded notes.
- `file_read` / `file_write` - scoped to a workspace dir, rejects path escapes.
- `sql_query` - read-only-by-convention sqlite query.
- `calculator` / `python_exec` - AST-based eval and a stdout-capturing exec.
- `http_get` - GET against an allowlist, with a private-address check (ssrf).

## reliability

`mas/recovery.py` has the bits that keep a run from dying on one bad call: retry
with backoff, a fallback from web search to the local kb, a circuit breaker, and
a max-iteration guard in the tool loop.

## observability

Decisions log as JSON via structlog with a per-run `trace_id` bound into
context. Each agent call is timed and its rough token cost recorded; `run.py`
prints a small timeline at the end and the frontend renders the same trace.

## running it

You need [Ollama](https://ollama.com) with a model pulled:

```
ollama pull mistral
pip install -r requirements.txt
python knowledge/seed.py      # build the sqlite kb
python run.py "how does iceberg handle late-arriving data"
```

The web API:

```
uvicorn mas.api:app --reload
```

and the frontend (Vite dev server, proxies to the backend):

```
cd frontend && npm install && npm run dev
```

Or bring the whole thing up with docker:

```
docker compose up
```

## benchmarks

There are 15 scenarios in `benchmarks/scenarios.json` split across simple,
complex, and adversarial/edge cases. The runner scores whether the answer
contains the facts we expect, and times it:

```
python -m benchmarks.run        # writes benchmarks/results/latest.json
python -m benchmarks.compare     # prints the table below
```

It runs offline in a mock-llm mode - the kb lookups are real, but there's no
model in the loop, so the accuracy is "did it retrieve the right facts" rather
than a language-quality judgement. From the last run:

```
system   |   simple |  complex |     edge |  overall |   avg_ms
single   |      80% |      60% |      80% |      73% |   0.71ms
multi    |     100% |     100% |      80% |      93% |   1.22ms
```

The whole gap is on **complex** tasks - the ones whose answer is spread across
more than one note. A single agent does one lookup and grabs the top hit; the
multi-agent path queries every matching topic and stitches them together, so it
covers the full question. On simple lookups and on the edge cases (empty input,
off-topic, injection attempts) the two are close - more agents don't help when
there's nothing extra to retrieve.

The cost is latency: multi-agent is ~1.7x slower here because it does several
lookups plus a synthesis pass. With a real model that multiplier lands on every
llm call, so it's a real tradeoff - spend the extra agents on genuinely
multi-part questions, not single lookups. Full writeup in
[benchmarks/FINDINGS.md](benchmarks/FINDINGS.md).

## tests

```
python -m pytest
```

The pure-python pieces (tools, recovery, routing, trace, benchmarks) are unit
tested and run without Ollama installed - the agent tests mock the LLM.
