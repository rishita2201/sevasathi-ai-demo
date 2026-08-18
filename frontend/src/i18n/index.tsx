import { createContext, useContext, useState, type ReactNode } from "react";
import type { LanguageCode } from "@/types";

export const LANGUAGES: { code: LanguageCode; label: string }[] = [
  { code: "en", label: "English" },
  { code: "ta", label: "தமிழ்" },
  { code: "hi", label: "हिन्दी" },
  { code: "te", label: "తెలుగు" },
  { code: "kn", label: "ಕನ್ನಡ" },
  { code: "ml", label: "മലയാളം" },
  { code: "bn", label: "বাংলা" },
  { code: "mr", label: "मराठी" },
];

type Dict = Record<string, string>;

const en: Dict = {
  tagline: "One AI. Every Service. Zero Compliance Confusion.",
  heroTitle: "Your multilingual AI companion for government services and MSME compliance.",
  heroSubtitle: "Understand schemes. Complete services. Track compliance. In your language.",
  askSevaSathi: "Ask SevaSathi",
  exploreServices: "Explore Government Services",
  msmeCompliance: "MSME Compliance",
  launchDemo: "🚀 Launch Demo",
  dashboard: "Dashboard",
  aiAssistant: "AI Assistant",
  services: "Government Services",
  schemes: "Schemes",
  compliance: "Compliance Center",
  documents: "Documents",
  analytics: "Analytics",
  admin: "Admin",
  settings: "Settings",
  goodEvening: "Good evening",
  goodMorning: "Good morning",
  goodAfternoon: "Good afternoon",
  complianceHealth: "Compliance Health",
  upcomingDeadlines: "Upcoming Deadlines",
  overdueItems: "Overdue Items",
  eligibleSchemes: "Eligible Schemes",
  documentsUploaded: "Documents Uploaded",
  newConversation: "New conversation",
  typeMessage: "Ask about schemes, compliance, documents...",
  send: "Send",
  applyNow: "Apply",
  checkEligibility: "Check Eligibility",
  viewDocuments: "View Documents",
  addReminder: "Add Reminder",
  explainSimply: "Explain Simply",
  translate: "Translate",
  yourNextActions: "Your Next 3 Actions",
  confidence: "Confidence",
  sources: "Sources",
  viewSource: "View Source",
  simpleMode: "Simple language",
};

const partial = (overrides: Partial<Dict>): Dict => ({ ...en, ...overrides });

const translations: Record<LanguageCode, Dict> = {
  en,
  ta: partial({
    tagline: "ஒரு AI. அனைத்து சேவைகளும். பூஜ்ஜிய இணக்கக் குழப்பம்.",
    dashboard: "டாஷ்போர்டு", aiAssistant: "AI உதவியாளர்", services: "அரசு சேவைகள்",
    schemes: "திட்டங்கள்", compliance: "இணக்க மையம்", documents: "ஆவணங்கள்",
    launchDemo: "🚀 டெமோவைத் தொடங்கு", complianceHealth: "இணக்க ஆரோக்கியம்",
    typeMessage: "திட்டங்கள், இணக்கம் பற்றி கேளுங்கள்...", send: "அனுப்பு",
  }),
  hi: partial({
    tagline: "एक एआई। हर सेवा। शून्य अनुपालन भ्रम।",
    dashboard: "डैशबोर्ड", aiAssistant: "एआई सहायक", services: "सरकारी सेवाएं",
    schemes: "योजनाएं", compliance: "अनुपालन केंद्र", documents: "दस्तावेज़",
    launchDemo: "🚀 डेमो शुरू करें", complianceHealth: "अनुपालन स्वास्थ्य",
    typeMessage: "योजनाओं, अनुपालन के बारे में पूछें...", send: "भेजें",
  }),
  te: partial({ dashboard: "డాష్‌బోర్డ్", aiAssistant: "AI సహాయకుడు", services: "ప్రభుత్వ సేవలు" }),
  kn: partial({ dashboard: "ಡ್ಯಾಶ್‌ಬೋರ್ಡ್", aiAssistant: "AI ಸಹಾಯಕ", services: "ಸರ್ಕಾರಿ ಸೇವೆಗಳು" }),
  ml: partial({ dashboard: "ഡാഷ്‌ബോർഡ്", aiAssistant: "AI സഹായി", services: "സർക്കാർ സേവനങ്ങൾ" }),
  bn: partial({ dashboard: "ড্যাশবোর্ড", aiAssistant: "এআই সহায়ক", services: "সরকারি পরিষেবা" }),
  mr: partial({ dashboard: "डॅशबोर्ड", aiAssistant: "एआय सहाय्यक", services: "सरकारी सेवा" }),
};

interface LanguageContextT {
  language: LanguageCode;
  setLanguage: (l: LanguageCode) => void;
  t: (key: keyof typeof en) => string;
}

const LanguageContext = createContext<LanguageContextT | null>(null);

export function LanguageProvider({ children }: { children: ReactNode }) {
  const [language, setLanguageState] = useState<LanguageCode>(
    (localStorage.getItem("sevasathi_lang") as LanguageCode) || "en"
  );
  const setLanguage = (l: LanguageCode) => {
    setLanguageState(l);
    localStorage.setItem("sevasathi_lang", l);
  };
  const t = (key: keyof typeof en) => translations[language][key] ?? en[key] ?? key;
  return (
    <LanguageContext.Provider value={{ language, setLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  const ctx = useContext(LanguageContext);
  if (!ctx) throw new Error("useLanguage must be used within LanguageProvider");
  return ctx;
}
