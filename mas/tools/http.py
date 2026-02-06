import ipaddress
import socket
import urllib.request
from urllib.parse import urlparse

from mas.tools.base import Tool, register
from mas.tools.limits import RateLimiter, with_retry

# started this as a wide-open "fetch any url" tool. then realized an agent could
# be coaxed into hitting 169.254.169.254 or localhost - classic ssrf. locked it
# to an allowlist and a private-range check.
ALLOWLIST = {
    "api.github.com",
    "pypi.org",
    "raw.githubusercontent.com",
    "hacker-news.firebaseio.com",
}

_limiter = RateLimiter(1.0)


def _is_private(host):
    try:
        ip = ipaddress.ip_address(socket.gethostbyname(host))
    except (socket.gaierror, ValueError):
        return True
    return ip.is_private or ip.is_loopback or ip.is_link_local


@with_retry(tries=3)
def _fetch(url, timeout):
    req = urllib.request.Request(url, headers={"User-Agent": "mas-agent/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(50000).decode("utf-8", "replace")


def http_get(url, timeout=10):
    host = urlparse(url).hostname or ""
    if host not in ALLOWLIST:
        return f"error: host '{host}' is not on the allowlist"
    if _is_private(host):
        return "error: refusing to contact a private address"
    _limiter.wait()
    return _fetch(url, timeout)


register(
    Tool(
        "http_get",
        "GET an allowlisted https url, returns body text (capped)",
        {"url": "full https url"},
        http_get,
    )
)
