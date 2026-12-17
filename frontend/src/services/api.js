import axios from "axios";

const TOKEN_KEY = "agri_access_token";
const USER_KEY = "agri_user";

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "/api",
  headers: { "Content-Type": "application/json" },
  timeout: 20000,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY);
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem(TOKEN_KEY);
      localStorage.removeItem(USER_KEY);
      window.dispatchEvent(new Event("agri:unauthorized"));
    }
    return Promise.reject(error);
  },
);

export const authApi = {
  register: (payload) => api.post("/auth/register", payload).then((response) => response.data),
  login: (payload) => api.post("/auth/login", payload).then((response) => response.data),
};

export const predictionApi = {
  predict: (text) => api.post("/predict/text", { text }).then((response) => response.data),
  predictVoice: (text) => api.post("/predict/voice", { text }).then((response) => response.data),
  transcribe: (file, language = "auto") => {
    const formData = new FormData();
    formData.append("audio", file);
    if (language !== "auto") formData.append("language", language);
    return api
      .post("/voice/transcribe", formData, {
        headers: { "Content-Type": "multipart/form-data" },
        timeout: 180000,
      })
      .then((response) => response.data);
  },
  history: (params) => api.get("/predictions", { params }).then((response) => response.data),
  dashboard: () => api.get("/dashboard/stats").then((response) => response.data),
  performance: () => api.get("/dashboard/performance").then((response) => response.data),
  health: () => api.get("/health").then((response) => response.data),
};

export const chatApi = {
  history: () => api.get("/chat/history").then((response) => response.data),
  send: (message, inputType = "text", language = "auto") =>
    api.post("/chat/message", {
      message,
      input_type: inputType,
      language,
    }).then((response) => response.data),
  clear: () => api.delete("/chat/history").then(() => null),
};

export function getApiErrorMessage(error) {
  const detail = error.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg).filter(Boolean).join(" ");
  }
  if (error.code === "ECONNABORTED") {
    return "The server took too long to respond. Please try again.";
  }
  if (!error.response) {
    return "Could not reach the API. Check that the backend is running.";
  }
  return "Something went wrong. Please try again.";
}

export const authStorageKeys = { token: TOKEN_KEY, user: USER_KEY };
