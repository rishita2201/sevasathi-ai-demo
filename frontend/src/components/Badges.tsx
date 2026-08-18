import clsx from "clsx";

const riskColors: Record<string, string> = {
  LOW: "bg-emerald-50 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300",
  MEDIUM: "bg-amber-50 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300",
  HIGH: "bg-orange-50 text-orange-700 dark:bg-orange-900/30 dark:text-orange-300",
  CRITICAL: "bg-red-50 text-red-700 dark:bg-red-900/30 dark:text-red-300",
};

export function RiskBadge({ level }: { level: string }) {
  return <span className={clsx("badge", riskColors[level] ?? riskColors.LOW)}>Risk: {level}</span>;
}

const confidenceColors: Record<string, string> = {
  High: "bg-emerald-50 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300",
  Medium: "bg-amber-50 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300",
  Low: "bg-red-50 text-red-700 dark:bg-red-900/30 dark:text-red-300",
};

export function ConfidenceBadge({ level }: { level: string }) {
  return <span className={clsx("badge", confidenceColors[level] ?? confidenceColors.Medium)}>Confidence: {level}</span>;
}

const statusColors: Record<string, string> = {
  upcoming: "bg-amber-50 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300",
  completed: "bg-emerald-50 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300",
  overdue: "bg-red-50 text-red-700 dark:bg-red-900/30 dark:text-red-300",
  at_risk: "bg-orange-50 text-orange-700 dark:bg-orange-900/30 dark:text-orange-300",
};

export function StatusBadge({ status }: { status: string }) {
  return <span className={clsx("badge capitalize", statusColors[status] ?? statusColors.upcoming)}>{status.replace("_", " ")}</span>;
}

const priorityColors: Record<string, string> = {
  low: "bg-slate-100 text-slate-600 dark:bg-navy-700 dark:text-slate-300",
  medium: "bg-blue-50 text-blue-700 dark:bg-blue-900/30 dark:text-blue-300",
  high: "bg-orange-50 text-orange-700 dark:bg-orange-900/30 dark:text-orange-300",
  critical: "bg-red-50 text-red-700 dark:bg-red-900/30 dark:text-red-300",
};

export function PriorityBadge({ priority }: { priority: string }) {
  return <span className={clsx("badge capitalize", priorityColors[priority] ?? priorityColors.medium)}>{priority}</span>;
}

export function SourceBadge({ verified }: { verified: string }) {
  return verified === "verified" ? (
    <span className="badge bg-indigo-50 text-indigo-700 dark:bg-indigo-900/30 dark:text-indigo-300">Verified Source</span>
  ) : (
    <span className="badge bg-slate-100 text-slate-600 dark:bg-navy-700 dark:text-slate-300">Demo Data</span>
  );
}
