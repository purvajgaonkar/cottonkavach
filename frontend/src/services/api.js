import { authFetch, withToken } from "./session";

// Empty string = same origin (Vite proxies /api to the backend).
export const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

async function request(path, options = {}) {
  const res = await authFetch(`${API_BASE}${path}`, {
    ...options,
    // After ...options, so custom headers add to the JSON content type
    // instead of replacing it.
    headers: { "Content-Type": "application/json", ...options.headers },
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    const error = new Error(typeof body.detail === "string" ? body.detail : `Request failed: ${res.status}`);
    error.status = res.status;
    throw error;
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

  authConfig: () => request("/api/auth/config"),

  pinStatus: (mobile) =>
    request("/api/auth/pin/status", { method: "POST", body: JSON.stringify({ mobile }) }),

  pinRegister: (mobile, pin) =>
    request("/api/auth/pin/register", { method: "POST", body: JSON.stringify({ mobile, pin }) }),

  pinLogin: (mobile, pin) =>
    request("/api/auth/pin/login", { method: "POST", body: JSON.stringify({ mobile, pin }) }),

  pinReset: (mobile, otp, pin) =>
    request("/api/auth/pin/reset", { method: "POST", body: JSON.stringify({ mobile, otp, pin }) }),

  demoLogin: () => request("/api/auth/demo-login", { method: "POST" }),

  logout: () => request("/api/auth/logout", { method: "POST" }),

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

    const res = await authFetch(`${API_BASE}/api/predict`, {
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

  getCropStatus: (userId) => request(`/api/farmer/${userId}/crop-status`),

  getWeather: (userId) => request(`/api/weather/${userId}`),

  getActivities: (userId) => request(`/api/farmer/${userId}/activities`),

  addActivity: (userId, entry) =>
    request(`/api/farmer/${userId}/activities`, {
      method: "POST",
      body: JSON.stringify(entry),
    }),

  deleteActivity: async (userId, activityId) => {
    const res = await authFetch(`${API_BASE}/api/farmer/${userId}/activities/${activityId}`, {
      method: "DELETE",
    });
    if (!res.ok) throw new Error(`Delete failed: ${res.status}`);
  },

  getFinance: (userId) => request(`/api/farmer/${userId}/finance`),

  getPestRisk: (userId) => request(`/api/pests/${userId}`),

  getSchemes: (userId) => request(`/api/schemes/${userId}`),

  listClaims: (userId) => request(`/api/claims/${userId}`),

  createClaim: (userId, claim) =>
    request(`/api/claims/${userId}`, { method: "POST", body: JSON.stringify(claim) }),

  getClaim: (userId, claimId) => request(`/api/claims/${userId}/${claimId}`),

  updateClaim: (userId, claimId, changes) =>
    request(`/api/claims/${userId}/${claimId}`, { method: "PATCH", body: JSON.stringify(changes) }),

  addClaimPhoto: async (userId, claimId, blob, { takenAt, position }) => {
    const form = new FormData();
    form.append("image", blob, "damage.jpg");
    form.append("taken_at", takenAt);
    if (position) {
      form.append("latitude", position.latitude);
      form.append("longitude", position.longitude);
      form.append("accuracy_m", position.accuracy);
    }
    const res = await authFetch(`${API_BASE}/api/claims/${userId}/${claimId}/photos`, { method: "POST", body: form });
    if (!res.ok) {
      const body = await res.json().catch(() => ({}));
      throw new Error(body.detail || "Photo upload failed");
    }
    return res.json();
  },

  deleteClaimPhoto: async (userId, claimId, photoId) => {
    const res = await authFetch(`${API_BASE}/api/claims/${userId}/${claimId}/photos/${photoId}`, { method: "DELETE" });
    if (!res.ok) throw new Error(`Delete failed: ${res.status}`);
  },

  claimPhotoUrl: (userId, claimId, photoId) => withToken(`${API_BASE}/api/claims/${userId}/${claimId}/photos/${photoId}`),

  getAlerts: (userId) => request(`/api/alerts/${userId}`),

  addAlert: (userId, alert) =>
    request(`/api/alerts/${userId}`, { method: "POST", body: JSON.stringify(alert) }),

  deleteAlert: async (userId, alertId) => {
    const res = await authFetch(`${API_BASE}/api/alerts/${userId}/${alertId}`, { method: "DELETE" });
    if (!res.ok) throw new Error(`Delete failed: ${res.status}`);
  },

  askExpert: async (userId, scanId, blob, note, symptomCheckId) => {
    const form = new FormData();
    form.append("scan_id", scanId);
    if (symptomCheckId) form.append("symptom_check_id", symptomCheckId);
    form.append("image", blob, "leaf.jpg");
    if (note) form.append("note", note);
    const res = await authFetch(`${API_BASE}/api/expert/farmer/${userId}/queries`, { method: "POST", body: form });
    if (!res.ok) {
      const body = await res.json().catch(() => ({}));
      throw new Error(body.detail || "Could not send to expert");
    }
    return res.json();
  },

  getExpertQueries: (userId) => request(`/api/expert/farmer/${userId}/queries`),

  // Expert review (KVK staff) — authorised by the access code, not a farmer id.
  expertQueue: (code, status = "pending") =>
    request(`/api/expert/review/queries?status=${status}`, { headers: { "X-Expert-Code": code } }),

  expertAnswer: (code, queryId, answer) =>
    request(`/api/expert/review/queries/${queryId}/answer`, {
      method: "POST",
      headers: { "X-Expert-Code": code },
      body: JSON.stringify(answer),
    }),

  expertImageUrl: (code, queryId) =>
    `${API_BASE}/api/expert/review/queries/${queryId}/image?code=${encodeURIComponent(code)}`,

  yieldEstimates: (userId) => request(`/api/harvest/${userId}/yield`),

  addYieldEstimate: (userId, payload) =>
    request(`/api/harvest/${userId}/yield`, { method: "POST", body: JSON.stringify(payload) }),

  deleteYieldEstimate: (userId, id) => request(`/api/harvest/${userId}/yield/${id}`, { method: "DELETE" }),

  sellingOverview: (userId) => request(`/api/harvest/${userId}/selling`),

  storageCheck: (payload) => request("/api/harvest/storage-check", { method: "POST", body: JSON.stringify(payload) }),

  cureAdvice: (userId, condition, lang, checkId) => {
    const params = new URLSearchParams({ lang });
    if (checkId) params.set("check_id", checkId);
    return request(`/api/cures/${userId}/${condition}?${params}`);
  },

  symptomGroups: (lang) => request(`/api/symptoms/groups?lang=${lang}`),

  symptomCheck: (userId, body) =>
    request(`/api/symptoms/${userId}/check`, { method: "POST", body: JSON.stringify(body) }),

  checkPesticideLabel: (text) => request("/api/labels/pesticide", { method: "POST", body: JSON.stringify({ text }) }),

  checkSeedLabel: (text) => request("/api/labels/seed", { method: "POST", body: JSON.stringify({ text }) }),

  getOutbreaks: (userId) => request(`/api/outbreaks/${userId}`),

  getBulletin: (userId) => request(`/api/bulletin/${userId}`),

  notifications: (userId) => request(`/api/notifications/${userId}`),

  markNotificationsSeen: (userId, keys) =>
    request(`/api/notifications/${userId}/seen`, { method: "POST", body: JSON.stringify({ keys }) }),

  sahayakStatus: () => request("/api/sahayak/status"),

  sahayakMessages: (userId) => request(`/api/sahayak/${userId}/messages`),

  sahayakAsk: (userId, question, lang) =>
    request(`/api/sahayak/${userId}/ask`, { method: "POST", body: JSON.stringify({ question, lang }) }),

  sahayakClear: (userId) => request(`/api/sahayak/${userId}/messages`, { method: "DELETE" }),

  expertExportUrl: (code) => `${API_BASE}/api/expert/review/export.csv?code=${encodeURIComponent(code)}`,

  addPestObservation: (userId, observation) =>
    request(`/api/pests/${userId}/observations`, {
      method: "POST",
      body: JSON.stringify(observation),
    }),

  getMarketPrices: (state = "Maharashtra") =>
    request(`/api/market/prices/current?${new URLSearchParams({ state })}`),

  getPriceHistory: (market, days = 30) =>
    request(
      `/api/market/prices/history?${new URLSearchParams({ market, days })}`
    ),

  getMarketStates: () => request("/api/market/prices/states"),

  getMsp: (state = "Maharashtra") =>
    request(`/api/market/prices/msp?${new URLSearchParams({ state })}`),

  getMarketNews: (lang) => request(`/api/market/news?${new URLSearchParams({ lang })}`),

  getCalendar: (userId, start, end) =>
    request(`/api/calendar/${userId}?${new URLSearchParams({ start, end })}`),

  getUpcomingTasks: (userId, days = 7) => request(`/api/calendar/${userId}/upcoming?days=${days}`),

  addTask: (userId, task) =>
    request(`/api/calendar/${userId}`, { method: "POST", body: JSON.stringify(task) }),

  updateTask: (userId, taskId, changes) =>
    request(`/api/calendar/${userId}/${taskId}`, { method: "PATCH", body: JSON.stringify(changes) }),

  deleteTask: async (userId, taskId) => {
    const res = await authFetch(`${API_BASE}/api/calendar/${userId}/${taskId}`, { method: "DELETE" });
    if (!res.ok) throw new Error(`Delete failed: ${res.status}`);
  },

  getCommunityPosts: (userId, { scope = "near", topic, mine, before } = {}) => {
    const params = new URLSearchParams({ user_id: userId, scope });
    if (topic) params.set("topic", topic);
    if (mine) params.set("mine", "true");
    if (before) params.set("before", before);
    return request(`/api/community/posts?${params}`);
  },

  communityNewCount: (userId, since, { scope = "near", topic, mine } = {}) => {
    const params = new URLSearchParams({ user_id: userId, since, scope });
    if (topic) params.set("topic", topic);
    if (mine) params.set("mine", "true");
    return request(`/api/community/posts/new-count?${params}`);
  },

  moderationQueue: (code, status = "reported") =>
    request(`/api/community/moderation/posts?status=${status}`, { headers: { "X-Moderator-Code": code } }),

  moderatePost: (code, postId, action) =>
    request(`/api/community/moderation/posts/${postId}`, {
      method: "POST",
      headers: { "X-Moderator-Code": code },
      body: JSON.stringify({ action }),
    }),

  moderationImageUrl: (code, postId) =>
    `${API_BASE}/api/community/moderation/posts/${postId}/image?code=${encodeURIComponent(code)}`,

  createCommunityPost: async (userId, { body, topic, image }) => {
    const form = new FormData();
    form.append("user_id", userId);
    form.append("body", body);
    form.append("topic", topic);
    if (image) form.append("image", image, "photo.jpg");
    const res = await authFetch(`${API_BASE}/api/community/posts`, { method: "POST", body: form });
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      throw new Error(typeof data.detail === "string" ? data.detail : "Post failed");
    }
    return res.json();
  },

  getCommunityPost: (userId, postId) =>
    request(`/api/community/posts/${postId}?${new URLSearchParams({ user_id: userId })}`),

  deleteCommunityPost: async (userId, postId) => {
    const res = await authFetch(`${API_BASE}/api/community/posts/${postId}?${new URLSearchParams({ user_id: userId })}`, {
      method: "DELETE",
    });
    if (!res.ok) throw new Error(`Delete failed: ${res.status}`);
  },

  addCommunityReply: (userId, postId, body) =>
    request(`/api/community/posts/${postId}/replies`, {
      method: "POST",
      body: JSON.stringify({ user_id: userId, body }),
    }),

  deleteCommunityReply: async (userId, postId, replyId) => {
    const res = await authFetch(
      `${API_BASE}/api/community/posts/${postId}/replies/${replyId}?${new URLSearchParams({ user_id: userId })}`,
      { method: "DELETE" }
    );
    if (!res.ok) throw new Error(`Delete failed: ${res.status}`);
  },

  toggleCommunityLike: (userId, postId) =>
    request(`/api/community/posts/${postId}/like`, { method: "POST", body: JSON.stringify({ user_id: userId }) }),

  reportCommunityPost: (userId, postId, reason) =>
    request(`/api/community/posts/${postId}/report`, {
      method: "POST",
      body: JSON.stringify({ user_id: userId, reason }),
    }),

  communityImageUrl: (postId) => `${API_BASE}/api/community/posts/${postId}/image`,

  listComplaints: (userId) => request(`/api/complaints/${userId}`),

  createComplaint: (userId, complaint) =>
    request(`/api/complaints/${userId}`, { method: "POST", body: JSON.stringify(complaint) }),

  getComplaint: (userId, complaintId) => request(`/api/complaints/${userId}/${complaintId}`),

  updateComplaint: (userId, complaintId, changes) =>
    request(`/api/complaints/${userId}/${complaintId}`, { method: "PATCH", body: JSON.stringify(changes) }),

  deleteComplaint: async (userId, complaintId) => {
    const res = await authFetch(`${API_BASE}/api/complaints/${userId}/${complaintId}`, { method: "DELETE" });
    if (!res.ok) throw new Error(`Delete failed: ${res.status}`);
  },

  addComplaintPhoto: async (userId, complaintId, blob, { takenAt, position }) => {
    const form = new FormData();
    form.append("image", blob, "proof.jpg");
    form.append("taken_at", takenAt);
    if (position) {
      form.append("latitude", position.latitude);
      form.append("longitude", position.longitude);
      form.append("accuracy_m", position.accuracy);
    }
    const res = await authFetch(`${API_BASE}/api/complaints/${userId}/${complaintId}/photos`, { method: "POST", body: form });
    if (!res.ok) {
      const body = await res.json().catch(() => ({}));
      throw new Error(body.detail || "Photo upload failed");
    }
    return res.json();
  },

  deleteComplaintPhoto: async (userId, complaintId, photoId) => {
    const res = await authFetch(`${API_BASE}/api/complaints/${userId}/${complaintId}/photos/${photoId}`, { method: "DELETE" });
    if (!res.ok) throw new Error(`Delete failed: ${res.status}`);
  },

  complaintPhotoUrl: (userId, complaintId, photoId) =>
    withToken(`${API_BASE}/api/complaints/${userId}/${complaintId}/photos/${photoId}`),

  getMarketSignal: (market) =>
    request(`/api/market/prices/signal?${new URLSearchParams({ market })}`),
};
