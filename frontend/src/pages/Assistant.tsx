import { useEffect, useRef, useState } from "react";
import { Send, Sparkles, Mic, Volume2, ToggleLeft, ToggleRight } from "lucide-react";
import { sendChatMessage } from "@/services/api";
import type { ChatMessageT } from "@/types";
import { ChatBubble } from "@/components/ChatBubble";
import { useLanguage } from "@/i18n";
import { useToast } from "@/components/Toast";

const SUGGESTED_PROMPTS = [
  "I run a textile business in Tamil Nadu. What government support can I get?",
  "What compliances are due this month?",
  "What documents do I need to register my business?",
  "Show me high-risk compliance items.",
];

export default function Assistant() {
  const [messages, setMessages] = useState<ChatMessageT[]>([]);
  const [input, setInput] = useState("");
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [simpleMode, setSimpleMode] = useState(false);
  const [listening, setListening] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);
  const { language, t } = useLanguage();
  const { push } = useToast();

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const handleSend = async (text?: string) => {
    const message = (text ?? input).trim();
    if (!message || loading) return;
    setInput("");
    setMessages((m) => [...m, { id: `u-${Date.now()}`, role: "user", content: message }]);
    setLoading(true);
    try {
      const res = await sendChatMessage(message, sessionId, language, simpleMode);
      setSessionId(res.session_id);
      setMessages((m) => [...m, {
        id: `a-${Date.now()}`, role: "assistant", content: res.answer, intent: res.intent,
        confidence: res.confidence, sources: res.sources, recommended_actions: res.recommended_actions,
      }]);
      if (res.warnings?.length) push(res.warnings[0], "info");
    } catch (e) {
      push("AI service is currently unavailable. Please check that the backend and Ollama are running.", "error");
      setMessages((m) => m.slice(0, -1));
    } finally {
      setLoading(false);
    }
  };

  const handleVoiceInput = () => {
    const SpeechRecognition = (window as any).webkitSpeechRecognition || (window as any).SpeechRecognition;
    if (!SpeechRecognition) {
      push("Voice input is not supported in this browser. Text input works perfectly.", "info");
      return;
    }
    const recognition = new SpeechRecognition();
    recognition.lang = language === "en" ? "en-IN" : `${language}-IN`;
    recognition.onstart = () => setListening(true);
    recognition.onend = () => setListening(false);
    recognition.onresult = (e: any) => setInput(e.results[0][0].transcript);
    recognition.start();
  };

  const handleReadAloud = (text: string) => {
    if (!("speechSynthesis" in window)) {
      push("Text-to-speech is not supported in this browser.", "info");
      return;
    }
    const utterance = new SpeechSynthesisUtterance(text);
    speechSynthesis.speak(utterance);
  };

  return (
    <div className="flex h-[calc(100vh-7rem)] flex-col">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold flex items-center gap-2"><Sparkles size={18} className="text-indigo-600" /> {t("aiAssistant")}</h1>
          <p className="text-xs text-slate-400">Grounded in local government &amp; compliance knowledge base</p>
        </div>
        <button onClick={() => setSimpleMode((s) => !s)}
                className="flex items-center gap-1.5 text-xs font-medium text-slate-500">
          {simpleMode ? <ToggleRight size={22} className="text-indigo-600" /> : <ToggleLeft size={22} />}
          {t("simpleMode")}
        </button>
      </div>

      <div className="flex-1 overflow-y-auto rounded-xl2 border border-slate-100 dark:border-navy-800 bg-slate-50/50 dark:bg-navy-900/50 p-5">
        {messages.length === 0 && (
          <div className="flex h-full flex-col items-center justify-center gap-4 text-center">
            <Sparkles size={32} className="text-indigo-300" />
            <p className="max-w-sm text-sm text-slate-400">
              Ask about government schemes, services, or MSME compliance — I'll cite my sources and suggest next actions.
            </p>
            <div className="grid gap-2 sm:grid-cols-2">
              {SUGGESTED_PROMPTS.map((p, i) => (
                <button key={i} onClick={() => handleSend(p)}
                        className="card px-4 py-2.5 text-left text-xs hover:-translate-y-0.5 hover:shadow-soft transition">
                  {p}
                </button>
              ))}
            </div>
          </div>
        )}
        <div className="space-y-5">
          {messages.map((m) => (
            <div key={m.id} className="group relative">
              <ChatBubble message={m} />
              {m.role === "assistant" && (
                <button onClick={() => handleReadAloud(m.content)}
                        className="mt-1 ml-11 inline-flex items-center gap-1 text-[11px] text-slate-400 hover:text-indigo-600">
                  <Volume2 size={12} /> Read Answer Aloud
                </button>
              )}
            </div>
          ))}
          {loading && (
            <div className="flex items-center gap-2 pl-11 text-sm text-slate-400">
              <span className="flex gap-1">
                <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-indigo-400 [animation-delay:-0.3s]" />
                <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-indigo-400 [animation-delay:-0.15s]" />
                <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-indigo-400" />
              </span>
              AI is thinking...
            </div>
          )}
          <div ref={bottomRef} />
        </div>
      </div>

      <div className="mt-4 flex items-center gap-2">
        <button onClick={handleVoiceInput} aria-label="Voice input"
                className={`btn-secondary !px-3 !py-3 ${listening ? "animate-pulse text-red-500" : ""}`}>
          <Mic size={16} />
        </button>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleSend()}
          placeholder={t("typeMessage")}
          className="flex-1 rounded-xl border border-slate-200 dark:border-navy-700 bg-white dark:bg-navy-800 px-4 py-3 text-sm
                     focus:outline-none focus:ring-2 focus:ring-indigo-400"
        />
        <button onClick={() => handleSend()} disabled={loading} className="btn-primary !px-4 !py-3">
          <Send size={16} />
        </button>
      </div>
    </div>
  );
}
