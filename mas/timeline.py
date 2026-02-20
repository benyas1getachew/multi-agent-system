def render(trace, width=30):
    """draw a little ascii gantt of agent steps in run order. each bar is scaled
    against the slowest step so you can eyeball where the time went."""
    steps = trace.steps
    if not steps:
        return "(no steps recorded)"
    slowest = max(s.ms for s in steps) or 1.0
    elapsed = 0.0
    lines = []
    for s in steps:
        bar = "#" * max(1, round(s.ms / slowest * width))
        lines.append(
            f"{s.agent:9} | {bar:<{width}} {s.ms:7.1f}ms  @{elapsed:7.1f}ms  {s.tokens_out:>4}tok"
        )
        elapsed += s.ms
    tot = trace.totals()
    lines.append(
        f"{'total':9} | {'':<{width}} {tot['ms']:7.1f}ms  "
        f"in={tot['tokens_in']} out={tot['tokens_out']}"
    )
    return "\n".join(lines)
