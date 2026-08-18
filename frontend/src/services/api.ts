import axios from "axios";
import type {
  AIResponse, ChatMessageT, GovernmentService, GovernmentScheme, ComplianceItem,
  CalendarEvent, RiskAssessment, DocumentAnalysis, BusinessProfile, DashboardData,
  NotificationT, SchemeRecommendation,
} from "@/types";

export const api = axios.create({ baseURL: "/api" });

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("sevasathi_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// ---- Auth ----
export async function demoLogin() {
  const { data } = await api.post("/auth/demo-login");
  localStorage.setItem("sevasathi_token", data.access_token);
  return data;
}

// ---- Chat ----
export async function sendChatMessage(message: string, sessionId: string | null, language: string,
                                       simpleMode = false): Promise<AIResponse> {
  const { data } = await api.post("/chat", { message, session_id: sessionId, language, simple_mode: simpleMode });
  return data;
}

export async function listChatSessions() {
  const { data } = await api.get("/chat/sessions");
  return data as { id: string; title: string; language: string }[];
}

export async function getSessionMessages(sessionId: string): Promise<ChatMessageT[]> {
  const { data } = await api.get(`/chat/sessions/${sessionId}/messages`);
  return data;
}

// ---- Services / Schemes ----
export async function listServices(category?: string, search?: string): Promise<GovernmentService[]> {
  const { data } = await api.get("/services", { params: { category, search } });
  return data;
}

export async function listSchemes(category?: string): Promise<GovernmentScheme[]> {
  const { data } = await api.get("/schemes", { params: { category } });
  return data;
}

export async function recommendSchemes(profile: BusinessProfile): Promise<SchemeRecommendation[]> {
  const { data } = await api.post("/schemes/recommend", profile);
  return data;
}

// ---- Compliance ----
export async function listCompliance(): Promise<ComplianceItem[]> {
  const { data } = await api.get("/compliance");
  return data;
}

export async function updateComplianceStatus(id: string, status: string) {
  const { data } = await api.put(`/compliance/${id}`, null, { params: { status } });
  return data;
}

export async function getComplianceCalendar(): Promise<CalendarEvent[]> {
  const { data } = await api.get("/compliance/calendar");
  return data;
}

export async function getComplianceRisk(): Promise<RiskAssessment> {
  const { data } = await api.get("/compliance/risk");
  return data;
}

// ---- Documents ----
export async function uploadDocument(file: File): Promise<DocumentAnalysis> {
  const formData = new FormData();
  formData.append("file", file);
  const { data } = await api.post("/documents/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function listDocuments() {
  const { data } = await api.get("/documents");
  return data;
}

// ---- Dashboard / Notifications / Profile ----
export async function getDashboard(): Promise<DashboardData> {
  const { data } = await api.get("/dashboard");
  return data;
}

export async function listNotifications(): Promise<NotificationT[]> {
  const { data } = await api.get("/notifications");
  return data;
}

export async function getProfile(): Promise<BusinessProfile | null> {
  const { data } = await api.get("/profile");
  return data;
}

export async function updateProfile(profile: BusinessProfile): Promise<BusinessProfile> {
  const { data } = await api.put("/profile", profile);
  return data;
}

// ---- Admin / Health / Analytics ----
export async function getHealth() {
  const { data } = await api.get("/health");
  return data;
}

export async function listKnowledgeDocs() {
  const { data } = await api.get("/rag/documents");
  return data;
}

export async function getAnalytics() {
  const { data } = await api.get("/analytics");
  return data;
}
