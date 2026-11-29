// Every call the dashboard makes to the server. Login uses an http-only cookie, so nothing is stored here.

async function request(path, options = {}) {
  const response = await fetch(path, {
    credentials: "same-origin",
    headers: options.body && !(options.body instanceof FormData) ? { "Content-Type": "application/json" } : {},
    ...options,
  });
  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      // Validation errors come as a list; show them as one readable line.
      detail = Array.isArray(body.detail)
        ? body.detail.map((d) => `${d.loc?.slice(-1)[0] ?? "field"}: ${d.msg}`).join("; ")
        : body.detail || detail;
    } catch {
      /* not JSON */
    }
    const error = new Error(detail);
    error.status = response.status;
    throw error;
  }
  return response.json();
}

const post = (path, body) => request(path, { method: "POST", body: body === undefined ? undefined : JSON.stringify(body) });

export const api = {
  // login
  me: () => request("/api/me"),
  login: (email, password) => post("/api/login", { email, password }),
  signup: (form) => post("/api/signup", form),
  logout: () => post("/api/logout"),
  demoLogins: () => request("/api/demo-logins"),

  // what the family sees
  elders: () => request("/api/elders"),
  elder: (id) => request(`/api/elders/${id}`),
  call: (elderId, callId) => request(`/api/elders/${elderId}/calls/${callId}`),
  decide: (orderId, approve) => post(`/api/orders/${orderId}/decision`, { approve }),

  // registration in steps, and helpers
  addElder: (body) => post("/api/elders", body),
  updateElder: (id, body) => request(`/api/elders/${id}`, { method: "PATCH", body: JSON.stringify(body) }),
  addHelper: (id, body) => post(`/api/elders/${id}/helpers`, body),
  describe: ({ audio, text }) => {
    // A spoken (or typed) description of the elder -> { transcript, fields }
    const form = new FormData();
    if (audio) form.append("audio", audio, "voice.webm");
    if (text) form.append("text", text);
    return request("/api/voice/describe", { method: "POST", body: form, headers: {} });
  },
  live: () => request("/api/live"),

  // admin
  status: () => request("/api/status"),
  runMorningCalls: () => post("/api/admin/morning-calls"),
  callElder: (id) => post(`/api/admin/elders/${id}/call`),
  noAnswer: (id) => post(`/api/admin/elders/${id}/no-answer`),
};
