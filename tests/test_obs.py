import json

import pytest

pytest.importorskip("structlog")

from mas.obs import bind_trace, configure, get_logger, new_trace_id


def test_logger_emits_json(capsys):
    configure()
    log = get_logger("test")
    log.info("agent_done", agent="research", chars=42)
    line = capsys.readouterr().out.strip().splitlines()[-1]
    rec = json.loads(line)
    assert rec["event"] == "agent_done"
    assert rec["agent"] == "research"
    assert rec["chars"] == 42


def test_trace_id_threads_into_logs(capsys):
    import structlog

    structlog.contextvars.clear_contextvars()
    configure()
    tid = bind_trace(new_trace_id())
    get_logger("test").info("step")
    rec = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert rec["trace_id"] == tid
    assert len(tid) == 12
