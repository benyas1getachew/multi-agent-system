from typing import TypedDict


class PipelineState(TypedDict, total=False):
    task: str
    findings: str
    insights: str
    draft: str
    review: str
    approved: bool
    revisions: int
