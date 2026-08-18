import { Bot, User } from "lucide-react";
import type { ChatMessageT } from "@/types";
import { ConfidenceBadge } from "./Badges";
import { SourceCitationCard } from "./SourceCitationCard";
import { ActionPlanCard } from "./ActionPlanCard";

export function ChatBubble({ message }: { message: ChatMessageT }) {
  const isUser = message.role === "user";
  return (
    <div className={`flex gap-3 ${isUser ? "flex-row-reverse" : ""}`}>
      <div className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full
        ${isUser ? "bg-slate-200 dark:bg-navy-700" : "bg-indigo-600 text-white"}`}>
        {isUser ? <User size={15} /> : <Bot size={15} />}
      </div>
      <div className={`max-w-[80%] space-y-3 ${isUser ? "items-end text-right" : ""}`}>
        <div className={`rounded-2xl px-4 py-2.5 text-sm leading-relaxed
          ${isUser ? "bg-indigo-600 text-white" : "bg-white dark:bg-navy-800 border border-slate-100 dark:border-navy-700"}`}>
          {message.content}
        </div>
        {!isUser && message.confidence && (
          <div className="flex items-center gap-2">
            <ConfidenceBadge level={message.confidence} />
          </div>
        )}
        {!isUser && message.sources && message.sources.length > 0 && (
          <div className="space-y-2">
            <p className="text-xs font-semibold text-slate-400">Sources</p>
            {message.sources.map((s, i) => <SourceCitationCard key={i} source={s as any} />)}
          </div>
        )}
        {!isUser && message.recommended_actions && message.recommended_actions.length > 0 && (
          <ActionPlanCard actions={message.recommended_actions as any} />
        )}
      </div>
    </div>
  );
}
