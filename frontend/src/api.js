export async function submitTask(task) {
  const resp = await fetch("/submit", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ task }),
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.detail || "submit failed");
  }
  return resp.json();
}

export async function fetchTrace(jobId) {
  const r = await fetch(`/trace/${jobId}`);
  if (!r.ok) return [];
  const body = await r.json();
  return body.trace || [];
}

// open a websocket for live progress. caller passes handlers for each message
// shape the backend sends (event / status).
export function openProgress(jobId, { onEvent, onDone }) {
  const proto = location.protocol === "https:" ? "wss" : "ws";
  const sock = new WebSocket(`${proto}://${location.host}/ws/${jobId}`);
  sock.onmessage = (msg) => {
    const data = JSON.parse(msg.data);
    if (data.ping) return; // keepalive, nothing to do
    if (data.event) onEvent(data.event);
    if (data.status) onDone(data);
  };
  return sock;
}
