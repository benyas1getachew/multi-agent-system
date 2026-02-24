from mas.jobs import JobStore


def test_create_and_get():
    s = JobStore()
    job = s.create("what is iceberg")
    assert job.status == "queued"
    assert s.get(job.id) is job
    assert len(job.id) == 12


def test_unknown_job_is_none():
    assert JobStore().get("nope") is None


def test_push_event_appends():
    s = JobStore()
    j = s.create("x")
    s.push_event(j.id, "research")
    s.push_event(j.id, "analysis")
    assert j.events == ["research", "analysis"]
    # pushing to a missing job is a no-op, not an error
    s.push_event("missing", "writer")
