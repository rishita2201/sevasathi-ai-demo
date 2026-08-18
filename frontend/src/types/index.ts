export interface SourceCitation {
  title: string;
  department: string;
  source: string;
  source_url?: string | null;
  is_verified_source: "verified" | "demo";
}

export interface RecommendedAction {
  title: string;
  priority: "low" | "medium" | "high" | "critical";
  estimated_effort: string;
  deadline?: string | null;
  action_type: string;
}

export interface SchemeRecommendation {
  scheme_id: string;
  name: string;
  short_code?: string | null;
  match_score: number;
  reasons: string[];
}

export interface AIResponse {
  intent: string;
  answer: string;
  confidence: "High" | "Medium" | "Low";
  sources: SourceCitation[];
  recommended_actions: RecommendedAction[];
  scheme_recommendations: SchemeRecommendation[];
  documents_required: string[];
  deadlines: string[];
  warnings: string[];
  language: string;
  session_id: string;
}

export interface ChatMessageT {
  id: string;
  role: "user" | "assistant";
  content: string;
  intent?: string;
  confidence?: string;
  sources?: SourceCitation[];
  recommended_actions?: RecommendedAction[];
}

export interface GovernmentService {
  id: string;
  name: string;
  category: string;
  description: string;
  eligibility: string;
  documents_required: string[];
  process_steps: string[];
  department: string;
  source: string;
  source_url?: string | null;
  is_verified_source: string;
}

export interface GovernmentScheme {
  id: string;
  name: string;
  short_code?: string | null;
  category: string;
  description: string;
  benefits: string;
  documents_required: string[];
  how_to_apply: string;
  department: string;
  source: string;
  source_url?: string | null;
  is_verified_source: string;
}

export interface ComplianceDeadline {
  id: string;
  due_date: string;
  completed: boolean;
  recommended_action?: string | null;
}

export interface ComplianceItem {
  id: string;
  title: string;
  category: string;
  description: string;
  frequency: string;
  responsible_person: string;
  documents_required: string[];
  source?: string | null;
  is_demo_data: boolean;
  status: "upcoming" | "completed" | "overdue" | "at_risk";
  priority: "low" | "medium" | "high" | "critical";
  deadlines: ComplianceDeadline[];
}

export interface CalendarEvent {
  id: string;
  compliance_item_id: string;
  title: string;
  category: string;
  due_date: string;
  status: string;
  color: "green" | "yellow" | "red" | "blue";
  priority: string;
  responsible_person: string;
  documents_required: string[];
  source?: string | null;
}

export interface RiskAssessment {
  score: number;
  risk_level: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
  reasons: string[];
  recommendations: string[];
  breakdown: Record<string, number>;
}

export interface DocumentAnalysis {
  document_id: string;
  filename: string;
  document_type?: string;
  summary?: string;
  important_dates: string[];
  detected_obligations: string[];
  action_items: string[];
  entities: Record<string, string>;
  risk_level: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
  confidence: string;
}

export interface BusinessProfile {
  id?: string;
  business_name: string;
  industry: string;
  business_type: string;
  state: string;
  district?: string;
  employees: number;
  annual_turnover_lakh: number;
  age_years: number;
  owner_gender?: string;
  owner_age?: number;
  registration_status: string;
  udyam_number?: string;
  gstin?: string;
}

export interface DashboardData {
  greeting_name: string;
  government_services: { eligible_schemes: number; recommended_schemes: SchemeRecommendation[] };
  msme_compliance: {
    upcoming_deadlines: number;
    overdue_items: number;
    completed_items: number;
    compliance_health: RiskAssessment;
  };
  ai_assistant: { recent_conversations: { id: string; title: string }[] };
  documents: { total_uploaded: number; requiring_attention: number };
  notifications: { unread: number };
}

export interface NotificationT {
  id: string;
  title: string;
  message: string;
  level: "critical" | "warning" | "success" | "info";
  is_read: boolean;
  created_at: string;
}

export type LanguageCode = "en" | "hi" | "ta" | "te" | "kn" | "ml" | "bn" | "mr";
