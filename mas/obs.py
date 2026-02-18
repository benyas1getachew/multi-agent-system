import logging
import sys
import uuid

import structlog

# json logs so agent decisions are greppable / shippable to a collector later.
# kept dead simple - one processor chain, render to stdout.
_configured = False


def configure(level=logging.INFO):
    global _configured
    if _configured:
        return
    logging.basicConfig(format="%(message)s", stream=sys.stdout, level=level)
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(level),
        cache_logger_on_first_use=True,
    )
    _configured = True


def get_logger(name):
    if not _configured:
        configure()
    return structlog.get_logger(name)


def new_trace_id():
    return uuid.uuid4().hex[:12]


def bind_trace(trace_id):
    """stick the trace id in contextvars so every log line in this run carries
    it without us threading it through each call."""
    structlog.contextvars.bind_contextvars(trace_id=trace_id)
    return trace_id
