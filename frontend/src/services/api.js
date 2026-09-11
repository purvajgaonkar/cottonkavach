const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...options.headers },
    ...options,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed: ${res.status}`);
  }
  return res.json();
}

export const api = {
  sendOtp: (mobile) =>
    request("/api/auth/send-otp", {
      method: "POST",
      body: JSON.stringify({ mobile }),
    }),

  verifyOtp: (mobile, otp) =>
    request("/api/auth/verify-otp", {
      method: "POST",
      body: JSON.stringify({ mobile, otp }),
    }),

  saveProfile: (userId, profile) =>
    request(`/api/farmer/${userId}/profile`, {
      method: "POST",
      body: JSON.stringify(profile),
    }),

  getProfile: (userId) => request(`/api/farmer/${userId}/profile`),

  predict: async (userId, file) => {
    const form = new FormData();

    form.append("image", file);
    form.append("user_id", userId);

    const res = await fetch(`${API_BASE}/api/predict`, {
      method: "POST",
      body: form,
    });

    if (!res.ok) {
      const body = await res.json().catch(() => ({}));
      throw new Error(
        body.detail || "Prediction request failed"
      );
    }

    return res.json();
  },

  getScans: (userId) => request(`/api/farmer/${userId}/scans`),
};
