// Accept either the backend origin (http://localhost:8000) or the full API
// base (http://localhost:8000/api/v1) from VITE_API_URL.
const configuredApiUrl = (import.meta.env.VITE_API_URL || "http://localhost:8000").trim().replace(/\/+$/, "");
const API_BASE = configuredApiUrl.endsWith("/api/v1")
  ? configuredApiUrl
  : `${configuredApiUrl}/api/v1`;

function formatErrorDetail(detail) {
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail.map((item) => {
      if (typeof item === "string") return item;
      if (!item || typeof item !== "object") return String(item);
      const location = Array.isArray(item.loc)
        ? item.loc.filter((part) => part !== "body").join(".")
        : "";
      const message = item.msg || item.message;
      if (message) return location ? `${location}: ${message}` : message;
      return JSON.stringify(item);
    }).join("; ");
  }
  if (detail && typeof detail === "object") {
    if (typeof detail.message === "string") return detail.message;
    if (typeof detail.msg === "string") return detail.msg;
    return JSON.stringify(detail);
  }
  return "Request failed";
}

async function request(path, options = {}) {
  const headers = new Headers(options.headers || {});
  const token = window.localStorage.getItem("ai-interviewer-token");
  if (token) headers.set("X-Session-Token", token);
  const response = await fetch(`${API_BASE}${path}`, { ...options, headers });
  const text = await response.text();
  let data = {};
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = { detail: text.slice(0, 500) };
    }
  }
  if (!response.ok) {
    const detail = formatErrorDetail(data.detail ?? data.message);
    const error = new Error(
      response.status === 404
        ? `${detail}. Check that the backend is running the latest project version and that VITE_API_URL points to the backend API (for example, http://localhost:8000 or http://localhost:8000/api/v1).`
        : detail
    );
    error.status = response.status;
    throw error;
  }
  return data;
}

export const createCandidate = (display_name) =>
  request("/candidates", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ display_name, privacy_acknowledged: true }) });

export const register = (payload) =>
  request("/auth/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

export const exchangeGoogleSignInCode = (code) =>
  request("/auth/google/exchange", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ code }),
  });

export const login = (payload) =>
  request("/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

export const getAccount = (candidateId) => request(`/auth/me/${candidateId}`);
export const logout = (candidateId) =>
  request(`/auth/logout/${candidateId}`, { method: "POST" });
export const getCandidateInterviews = (candidateId) =>
  request(`/candidates/${candidateId}/interviews`);
export const chatWithPriya = (candidate_id, message, history) =>
  request("/assistant/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ candidate_id, message, history }),
  });

export const demoChatWithPriya = (message, history) =>
  request("/assistant/demo-chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, history }),
  });

export const uploadResume = async (candidateId, file) => {
  const form = new FormData();
  form.append("candidate_id", candidateId);
  form.append("file", file);
  return request("/resumes", { method: "POST", body: form });
};

export const updateResume = (resumeId, profile) =>
  request(`/resumes/${resumeId}`, { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify(profile) });

export const createInterview = (payload) =>
  request("/interviews", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });

export const submitAnswer = (interviewId, answer_text) =>
  request(`/interviews/${interviewId}/answers`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ answer_text }) });
export const retryEvaluation = (interviewId) =>
  request(`/interviews/${interviewId}/answers/retry-evaluation`, { method: "POST" });

export const getInterview = (interviewId) => request(`/interviews/${interviewId}`);
export const completeInterview = (interviewId) => request(`/interviews/${interviewId}/complete`, { method: "POST" });
export const getReport = (interviewId) => request(`/interviews/${interviewId}/report`);
export const deleteInterview = (interviewId) => request(`/interviews/${interviewId}`, { method: "DELETE" });
export const deleteCandidate = (candidateId) => request(`/candidates/${candidateId}`, { method: "DELETE" });
export const getVideoStatus = () => request("/video/status");
export const createVideoSession = (candidate_id, interview_id) =>
  request("/video/sessions", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ candidate_id, interview_id }) });
export const endVideoSession = (sessionId) =>
  request(`/video/sessions/${sessionId}/end`, { method: "POST" });
export const finishVideoSegment = (interviewId) =>
  request(`/interviews/${interviewId}/video/finish`, { method: "POST" });
export const pauseInterview = (interviewId) => request(`/interviews/${interviewId}/pause`, { method: "POST" });
export const resumeInterview = (interviewId) => request(`/interviews/${interviewId}/resume`, { method: "POST" });
export const transcribeAudio = async (blob, candidate_id) => {
  const form = new FormData();
  form.append("file", blob, "answer.webm");
  form.append("candidate_id", candidate_id);
  return request("/audio/transcribe", { method: "POST", body: form });
};
export const synthesizeSpeech = (candidate_id, text) =>
  request("/audio/synthesize", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ candidate_id, text }),
  });
