MAX_REVISIONS = 2


def review_route(state):
    """where to go after review. stop if approved, or if we've already spent the
    revision budget - without the cap the writer<->review loop never ends when
    the reviewer is never quite satisfied."""
    if state.get("approved"):
        return "done"
    if state.get("revisions", 0) >= MAX_REVISIONS:
        return "done"
    return "revise"
