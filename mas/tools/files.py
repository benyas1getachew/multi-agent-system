from pathlib import Path

from mas.tools.base import Tool, register

# keep file ops under a workspace dir so an agent can't wander the filesystem
WORKSPACE = Path(__file__).resolve().parents[2] / "workspace"


def _safe(path):
    WORKSPACE.mkdir(exist_ok=True)
    p = (WORKSPACE / path).resolve()
    if p != WORKSPACE and WORKSPACE not in p.parents:
        raise ValueError("path escapes the workspace")
    return p


def file_write(path, content):
    p = _safe(path)
    p.write_text(content, encoding="utf-8")
    return f"wrote {len(content)} chars to {path}"


def file_read(path):
    return _safe(path).read_text(encoding="utf-8")


register(
    Tool(
        "file_write",
        "write text to a file inside the workspace",
        {"path": "relative path", "content": "text to write"},
        file_write,
    )
)
register(
    Tool(
        "file_read",
        "read a text file from the workspace",
        {"path": "relative path"},
        file_read,
    )
)
