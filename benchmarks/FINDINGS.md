# Benchmark findings

Run with `python -m benchmarks.run` (writes `results/latest.json`), then
`python -m benchmarks.compare` for the table below. Numbers here come straight
from that artifact - mock-llm offline mode, so the kb lookups are real but
there's no model in the loop. Treat the accuracy as "did the answer contain the
facts we expected", not a language-quality score.

```
system   |   simple |  complex |     edge |  overall |   avg_ms
---------------------------------------------------------------
single   |      80% |      60% |      80% |      73% |   0.71ms
multi    |     100% |     100% |      80% |      93% |   1.22ms
```

## when multi-agent wins

The gap is entirely on **complex** tasks (60% -> 100%). Those are the prompts
that need facts spread across more than one note - "exactly-once in kafka" lives
in a different note than "kafka partitions", and the iceberg snapshot answer
isn't in the same note as hidden partitioning. The single agent does one lookup
and returns the top hit, so it grabs whichever note happens to sort first and
misses the rest. The multi-agent path queries every matching topic and stitches
the notes together, so it covers the whole question.

Simple tasks went 80% -> 100% for the same reason on a smaller scale (a couple of
the "simple" prompts still wanted a fact from the second note).

## when it doesn't

**Edge cases are a wash (80% each).** Empty input, off-topic questions, and the
prompt-injection / sql-injection attempts are handled the same way by both - no
topic matches, so both return "no relevant notes" gracefully. More agents don't
help when there's nothing to retrieve. One airflow edge case fails for both
because the expected keyword only appears in the note title, not the body.

## the tradeoff

Multi-agent is ~1.7x slower on average (0.71ms -> 1.22ms here) because it issues
several kb queries and a synthesis pass instead of one shot. With a real llm in
the loop that multiplier lands on every model call, not just a sqlite read, so
the latency cost is much steeper in production. The rule of thumb: pay for the
extra agents when questions are genuinely multi-part; for lookup-style queries a
single agent is cheaper and just as accurate.
