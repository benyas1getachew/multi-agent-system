import threading
import uuid
from dataclasses import asdict, dataclass, field
from typing import Optional


@dataclass
class Job:
    id: str
    task: str
    status: str = "queued"  # queued -> running -> done | error
    result: str = ""
    error: str = ""
    events: list = field(default_factory=list)
    trace: list = field(default_factory=list)

    def as_dict(self) -> dict:
        return asdict(self)


class JobStore:
    """tiny in-memory job table. fine for a single-process demo - swap for redis
    if this ever needs to survive a restart or scale past one worker."""

    def __init__(self):
        self._jobs = {}
        self._lock = threading.Lock()

    def create(self, task: str) -> Job:
        jid = uuid.uuid4().hex[:12]
        job = Job(jid, task)
        with self._lock:
            self._jobs[jid] = job
        return job

    def get(self, jid: str) -> Optional[Job]:
        return self._jobs.get(jid)

    def push_event(self, jid, message):
        job = self._jobs.get(jid)
        if job is not None:
            job.events.append(message)
