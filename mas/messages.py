from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


def _now():
    return datetime.now(timezone.utc).isoformat()


class AgentMessage(BaseModel):
    """what one agent hands to the next. content is the payload, context is the
    accumulated state the receiver needs, metadata is for tracing/debugging."""

    sender: str
    receiver: str
    content: Any
    context: dict = Field(default_factory=dict)
    metadata: dict = Field(default_factory=dict)
    ts: str = Field(default_factory=_now)

    def forward(self, to, content, **ctx):
        merged = {**self.context, **ctx}
        return AgentMessage(
            sender=self.receiver, receiver=to, content=content, context=merged
        )
