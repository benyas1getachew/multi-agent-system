import ast
import contextlib
import io
import operator

from mas.tools.base import Tool, register

_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
}


def _eval(node):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.BinOp):
        return _OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp):
        return _OPS[type(node.op)](_eval(node.operand))
    raise ValueError(f"unsupported expression: {ast.dump(node)}")


def calculator(expression):
    """eval an arithmetic expression without touching python's eval()."""
    return _eval(ast.parse(expression, mode="eval").body)


# restricted builtins. not a real sandbox - good enough for trusted local use,
# would not expose this on a server.
_SAFE_BUILTINS = {
    "print": print,
    "range": range,
    "len": len,
    "sum": sum,
    "min": min,
    "max": max,
    "abs": abs,
    "round": round,
    "sorted": sorted,
}


def python_exec(code):
    buf = io.StringIO()
    g = {"__builtins__": _SAFE_BUILTINS}
    with contextlib.redirect_stdout(buf):
        exec(code, g, {})
    return buf.getvalue()


register(Tool("calculator", "evaluate an arithmetic expression", {"expression": "math expr"}, calculator))
register(Tool("python_exec", "run a short python snippet, returns stdout", {"code": "python source"}, python_exec))
