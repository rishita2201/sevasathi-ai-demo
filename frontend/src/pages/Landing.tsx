import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Sparkles, ShieldCheck, Landmark, Languages, ArrowRight, CheckCircle2 } from "lucide-react";
import { useAuth } from "@/hooks/useAuth";
import { LANGUAGES } from "@/i18n";

const differentiators = [
  { icon: Sparkles, title: "AI Action Plan", desc: "Every answer ends with your Next 3 Actions — priority, effort, and deadline included. Not a chatbot; an action copilot." },
  { icon: Languages, title: "One Query → Complete Journey", desc: "Ask one question and get registrations, licenses, schemes, documents, and compliance obligations — all at once." },
  { icon: ShieldCheck, title: "Grounded, Never Invented", desc: "Every factual answer is retrieved from a local knowledge base and cited. Low-confidence answers say so honestly." },
];

const scenarios = [
  "Which government schemes am I eligible for?",
  "What compliances are due this month?",
  "Explain this government notice in simple Tamil.",
  "What documents do I need to register my business?",
  "Show me high-risk compliance items.",
];

export default function Landing() {
  const navigate = useNavigate();
  const { startDemo, loading } = useAuth();

  const handleDemo = async () => {
    await startDemo();
    navigate("/app/dashboard");
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-50 to-white dark:from-navy-950 dark:to-navy-900">
      <header className="mx-auto flex max-w-6xl items-center justify-between px-6 py-6">
        <div className="flex items-center gap-2">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-indigo-600 font-bold text-white">S</div>
          <span className="font-bold">SevaSathi AI</span>
        </div>
        <button onClick={handleDemo} disabled={loading} className="btn-secondary">
          Sign in / Launch Demo
        </button>
      </header>

      <section className="mx-auto max-w-4xl px-6 pb-16 pt-10 text-center">
        <motion.span initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }}
          className="inline-flex items-center gap-1.5 rounded-full border border-indigo-200 bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700 dark:border-indigo-800 dark:bg-indigo-900/30 dark:text-indigo-300">
          <Sparkles size={12} /> One AI. Every Service. Zero Compliance Confusion.
        </motion.span>

        <motion.h1 initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}
          className="mt-6 text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white sm:text-5xl">
          Your multilingual AI companion for <span className="text-indigo-600">government services</span> and{" "}
          <span className="text-indigo-600">MSME compliance</span>.
        </motion.h1>

        <motion.p initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}
          className="mx-auto mt-5 max-w-xl text-lg text-slate-500 dark:text-slate-400">
          Understand schemes. Complete services. Track compliance. In your language.
        </motion.p>

        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }}
          className="mt-8 flex flex-wrap items-center justify-center gap-3">
          <button onClick={handleDemo} disabled={loading} className="btn-primary !px-6 !py-3 text-base">
            🚀 Launch Demo <ArrowRight size={16} />
          </button>
          <button onClick={handleDemo} className="btn-secondary !px-6 !py-3 text-base">Ask SevaSathi</button>
          <button onClick={handleDemo} className="btn-secondary !px-6 !py-3 text-base">Explore Government Services</button>
        </motion.div>

        <div className="mt-6 flex flex-wrap items-center justify-center gap-2 text-xs text-slate-400">
          {LANGUAGES.map((l, i) => (
            <span key={l.code}>{l.label}{i < LANGUAGES.length - 1 ? " ·" : ""}</span>
          ))}
        </div>
      </section>

      {/* Citizen -> AI -> Services / MSME -> AI -> Compliance visual */}
      <section className="mx-auto max-w-5xl px-6 pb-16">
        <div className="grid gap-4 sm:grid-cols-2">
          {[
            { from: "Citizen", to: "Government Services", icon: Landmark, color: "indigo" },
            { from: "MSME Owner", to: "Compliance Tracking", icon: ShieldCheck, color: "emerald" },
          ].map((flow, i) => (
            <motion.div key={i} initial={{ opacity: 0, scale: 0.97 }} whileInView={{ opacity: 1, scale: 1 }}
              viewport={{ once: true }} className="card flex items-center justify-between p-6">
              <span className="text-sm font-semibold">{flow.from}</span>
              <ArrowRight size={16} className="text-slate-300" />
              <div className="flex h-10 w-10 items-center justify-center rounded-full bg-indigo-600 text-white text-xs font-bold">AI</div>
              <ArrowRight size={16} className="text-slate-300" />
              <span className="flex items-center gap-1.5 text-sm font-semibold"><flow.icon size={15} /> {flow.to}</span>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Differentiators */}
      <section className="mx-auto max-w-5xl px-6 pb-16">
        <h2 className="mb-6 text-center text-2xl font-bold">Not a generic chatbot</h2>
        <div className="grid gap-5 sm:grid-cols-3">
          {differentiators.map((d, i) => (
            <motion.div key={i} initial={{ opacity: 0, y: 16 }} whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }} transition={{ delay: i * 0.1 }} className="card p-6">
              <d.icon className="text-indigo-600" size={22} />
              <h3 className="mt-3 font-semibold">{d.title}</h3>
              <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{d.desc}</p>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Demo scenarios */}
      <section className="mx-auto max-w-4xl px-6 pb-16">
        <h2 className="mb-6 text-center text-2xl font-bold">Try a demo scenario</h2>
        <div className="grid gap-3 sm:grid-cols-2">
          {scenarios.map((s, i) => (
            <button key={i} onClick={handleDemo}
              className="card flex items-center gap-3 p-4 text-left text-sm hover:-translate-y-0.5 hover:shadow-soft transition">
              <CheckCircle2 size={16} className="shrink-0 text-emerald-500" /> {s}
            </button>
          ))}
        </div>
      </section>

      <footer className="border-t border-slate-100 dark:border-navy-800 py-8 text-center text-xs text-slate-400">
        SevaSathi AI — Built with free/open-source AI (Ollama + ChromaDB). Government/MSME data clearly labeled Verified or Demo.
      </footer>
    </div>
  );
}
