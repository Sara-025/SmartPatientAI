const BASE = import.meta.env.VITE_API_BASE || "";

function formatError(detail, status) {
  if (Array.isArray(detail)) {
    // FastAPI validation errors
    return detail
      .map((d) => `${(d.loc || []).slice(1).join(".") || "input"}: ${d.msg}`)
      .join("; ");
  }
  return typeof detail === "string" ? detail : `Request failed (${status})`;
}

async function request(path, options = {}) {
  let res;
  try {
    res = await fetch(`${BASE}/api${path}`, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
  } catch {
    throw new Error("Cannot reach the SmartPatient API. Is the backend running on port 8000?");
  }
  if (res.status === 204) return null;
  const data = await res.json().catch(() => null);
  if (!res.ok) throw new Error(formatError(data?.detail, res.status));
  return data;
}

const body = (method, payload) => ({ method, body: JSON.stringify(payload) });

export const api = {
  health: () => request("/health"),
  model: () => request("/model"),
  dashboard: () => request("/dashboard"),
  patients: (params = {}) => {
    const q = new URLSearchParams(Object.entries(params).filter(([, v]) => v)).toString();
    return request(`/patients${q ? `?${q}` : ""}`);
  },
  patient: (id) => request(`/patients/${id}`),
  createPatient: (p) => request("/patients", body("POST", p)),
  deletePatient: (id) => request(`/patients/${id}`, { method: "DELETE" }),
  addObservation: (id, o) => request(`/patients/${id}/observations`, body("POST", o)),
  predict: (p) => request("/predict", body("POST", p)),
  seedDemo: (n = 25) => request(`/demo/seed?n=${n}`, { method: "POST" }),
};
