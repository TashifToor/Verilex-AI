import api from "./api";

// ---------- Auth ----------
export interface AuthUser {
  id: string;
  email: string;
  username: string;
  full_name?: string;
  company?: string;
  plan?: "free" | "pro" | "enterprise";
  [key: string]: unknown;
}

export interface LoginResponseData {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: AuthUser;
}

export const authApi = {
  signup: (payload: {
    email: string;
    username: string;
    password: string;
    full_name?: string;
    company?: string;
  }) => api.post<{ data: LoginResponseData }>("/auth/signup", payload).then((r) => r.data.data),

  login: (payload: { email: string; password: string }) =>
    api.post<{ data: LoginResponseData }>("/auth/login", payload).then((r) => r.data.data),

  logout: () => api.post("/auth/logout"),

  changePassword: (payload: { current_password: string; new_password: string }) =>
    api.post("/auth/change-password", payload).then((r) => r.data.data),
};

// ---------- Users ----------
export const usersApi = {
  getProfile: () => api.get("/users/profile").then((r) => r.data.data),
  updateProfile: (payload: Record<string, unknown>) =>
    api.put("/users/profile", payload).then((r) => r.data.data),
  getStatsOverview: () => api.get("/users/stats/overview").then((r) => r.data.data),
  deleteAccount: () => api.delete("/users/profile").then((r) => r.data.data),
  updatePlan: (plan: "free" | "pro" | "enterprise") =>
    api.put("/users/plan", { plan }).then((r) => r.data.data),
};

// ---------- Documents ----------
// NOTE: backend /documents/upload currently accepts filename/file_type/document_type
// as query params (no real file bytes yet) — see DEPLOYMENT notes.
export const documentsApi = {
  upload: (file: File, documentType?: string) => {
    const formData = new FormData();
    formData.append("file", file);
    if (documentType) formData.append("document_type", documentType);
    // Let the browser set Content-Type itself (it needs to add the
    // multipart boundary) — passing a fixed header here would break the
    // upload, since it overrides the instance's default JSON header
    // without the required boundary parameter.
    return api
      .post("/documents/upload", formData, { headers: { "Content-Type": undefined } })
      .then((r) => r.data.data);
  },
  list: (skip = 0, limit = 20) =>
    api.get("/documents", { params: { skip, limit } }).then((r) => r.data.data),
  getRecent: () => api.get("/documents/recent").then((r) => r.data.data),
  getById: (id: string) => api.get(`/documents/${id}`).then((r) => r.data.data),
  remove: (id: string) => api.delete(`/documents/${id}`).then((r) => r.data.data),
};

// ---------- Contracts ----------
export const contractsApi = {
  analyze: (payload: { document_id: string; contract_type?: string }) =>
    api.post("/contracts/analyze", payload).then((r) => r.data.data),
  list: (skip = 0, limit = 20) =>
    api.get("/contracts", { params: { skip, limit } }).then((r) => r.data.data),
  getHighRisk: () => api.get("/contracts/high-risk").then((r) => r.data.data),
  getById: (id: string) => api.get(`/contracts/${id}`).then((r) => r.data.data),
  remove: (id: string) => api.delete(`/contracts/${id}`).then((r) => r.data.data),
};

// ---------- Scam Detection ----------
export const scamsApi = {
  detect: (documentId: string) =>
    api.post("/scams/detect", null, { params: { document_id: documentId } }).then((r) => r.data.data),
  list: (skip = 0, limit = 20) =>
    api.get("/scams", { params: { skip, limit } }).then((r) => r.data.data),
  getById: (id: string) => api.get(`/scams/${id}`).then((r) => r.data.data),
  remove: (id: string) => api.delete(`/scams/${id}`).then((r) => r.data.data),
};

// ---------- Business Verification ----------
export const businessApi = {
  verify: (payload: { business_name: string; website_url?: string }) =>
    api.post("/business/verify", null, { params: payload }).then((r) => r.data.data),
  list: (skip = 0, limit = 20) =>
    api.get("/business", { params: { skip, limit } }).then((r) => r.data.data),
  getSuspicious: () => api.get("/business/suspicious").then((r) => r.data.data),
  getVerified: () => api.get("/business/verified").then((r) => r.data.data),
  getById: (id: string) => api.get(`/business/${id}`).then((r) => r.data.data),
  remove: (id: string) => api.delete(`/business/${id}`).then((r) => r.data.data),
};

// ---------- Legal Assistant ----------
export const legalApi = {
  ask: (question: string) =>
    api.post("/legal/ask", null, { params: { question } }).then((r) => r.data.data),
  createSession: (documentId?: string) =>
    api.post("/legal/session", { document_id: documentId }).then((r) => r.data.data),
  sendMessage: (chatId: string, message: string) =>
    api.post(`/legal/${chatId}/message`, { message }).then((r) => r.data.data),
  getHistory: (chatId: string) => api.get(`/legal/${chatId}`).then((r) => r.data.data),
  list: (skip = 0, limit = 20) =>
    api.get("/legal", { params: { skip, limit } }).then((r) => r.data.data),
  getRecent: () => api.get("/legal/recent").then((r) => r.data.data),
  remove: (chatId: string) => api.delete(`/legal/${chatId}`).then((r) => r.data.data),
};

// ---------- Reports ----------
export const reportsApi = {
  list: (skip = 0, limit = 20, reportType?: string) =>
    api.get("/reports", { params: { skip, limit, report_type: reportType } }).then((r) => r.data.data),
  getRecent: () => api.get("/reports/recent").then((r) => r.data.data),
  getStatsOverview: () => api.get("/reports/stats/overview").then((r) => r.data.data),
  getById: (id: string) => api.get(`/reports/${id}`).then((r) => r.data.data),
  export: (id: string, exportFormat: string) =>
    api.post(`/reports/${id}/export`, null, { params: { export_format: exportFormat } }).then((r) => r.data.data),
  remove: (id: string) => api.delete(`/reports/${id}`).then((r) => r.data.data),
};

// ---------- Settings ----------
export const settingsApi = {
  get: () => api.get("/settings").then((r) => r.data.data),
  update: (payload: Record<string, unknown>) => api.put("/settings", payload).then((r) => r.data.data),
  getNotifications: () => api.get("/settings/notifications").then((r) => r.data.data),
  updateNotifications: (payload: Record<string, unknown>) =>
    api.put("/settings/notifications", payload).then((r) => r.data.data),
  getPrivacy: () => api.get("/settings/privacy").then((r) => r.data.data),
  updatePrivacy: (payload: Record<string, unknown>) =>
    api.put("/settings/privacy", payload).then((r) => r.data.data),
  getSecurity: () => api.get("/settings/security").then((r) => r.data.data),
  updateSecurity: (payload: Record<string, unknown>) =>
    api.put("/settings/security", payload).then((r) => r.data.data),
};