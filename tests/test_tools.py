import sqlite3

import pytest

from mas.tools.base import Tool, register, registry
from mas.tools.compute import calculator, python_exec
from mas.tools.db import sql_query
from mas.tools.files import file_read, file_write
from mas.tools.http import http_get
from mas.tools.runtime import ToolRunner, dispatch


def test_calculator():
    assert calculator("2 + 2 * 3") == 8


def test_python_exec_captures_stdout():
    assert python_exec("print('hi')").strip() == "hi"


def test_file_roundtrip():
    file_write("note.txt", "hello")
    assert file_read("note.txt") == "hello"


def test_file_write_rejects_escape():
    with pytest.raises(ValueError):
        file_write("../escape.txt", "x")


def test_http_allowlist_blocks_localhost():
    assert "allowlist" in http_get("http://localhost/x")


def test_sql_query(tmp_path):
    db = tmp_path / "t.sqlite"
    conn = sqlite3.connect(db)
    conn.execute("create table t (a)")
    conn.execute("insert into t values (1)")
    conn.commit()
    conn.close()
    assert sql_query(str(db), "select a from t") == [{"a": 1}]


def test_dispatch_unknown_tool():
    assert "no tool" in dispatch({"tool": "does_not_exist", "args": {}})


class _ScriptLLM:
    def __init__(self, script):
        self.script = script
        self.n = 0

    def invoke(self, prompt):
        out = self.script[self.n]
        self.n += 1
        return type("M", (), {"content": out})()


def test_tool_inside_runner():
    register(Tool("echo", "echo back", {"x": "v"}, lambda x: x))
    llm = _ScriptLLM(
        ['{"tool": "calculator", "args": {"expression": "6*7"}}', '{"answer": "42"}']
    )
    runner = ToolRunner(llm, tools=[registry["calculator"]])
    assert runner.run("compute 6*7") == "42"


def test_runner_hits_max_steps():
    # model that never answers, just keeps calling the tool
    looping = _ScriptLLM(['{"tool": "calculator", "args": {"expression": "1+1"}}'] * 10)
    runner = ToolRunner(looping, tools=[registry["calculator"]], max_steps=3)
    out = runner.run("loop forever")
    assert "max steps" in out
