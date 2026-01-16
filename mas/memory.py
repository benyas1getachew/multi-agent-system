from collections import deque


class SlidingWindowMemory:
    """keeps the last n turns so an agent doesn't forget what it did two steps
    ago. turn-based for now."""

    def __init__(self, max_turns=10):
        self.max_turns = max_turns
        self._turns = deque(maxlen=max_turns)

    def add(self, role, content):
        self._turns.append((role, content))

    def history(self):
        return list(self._turns)

    def clear(self):
        self._turns.clear()

    # TODO: token-based window instead of turn count, mistral context is tight
