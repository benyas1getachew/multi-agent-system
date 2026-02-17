import json

import pytest

pytest.importorskip("structlog")

from mas.obs import configure, get_logger


def test_logger_emits_json(capsys):
    configure()
    log = get_logger("test")
    log.info("agent_done", agent="research", chars=42)
    line = capsys.readouterr().out.strip().splitlines()[-1]
    rec = json.loads(line)
    assert rec["event"] == "agent_done"
    assert rec["agent"] == "research"
    assert rec["chars"] == 42
