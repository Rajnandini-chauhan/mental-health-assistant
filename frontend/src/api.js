const BASE = "/api";

async function handle(res) {
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed with ${res.status}`);
  }
  return res.json();
}

export function sendMessage(sessionId, message) {
  return fetch(`${BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, message }),
  }).then(handle);
}

export function fetchHistory(sessionId) {
  return fetch(`${BASE}/sessions/${sessionId}/history`).then(handle);
}

export function clearSession(sessionId) {
  return fetch(`${BASE}/sessions/${sessionId}`, { method: "DELETE" }).then(handle);
}
