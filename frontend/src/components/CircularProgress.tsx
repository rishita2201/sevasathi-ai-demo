export function CircularProgress({ value, size = 140, label }: { value: number; size?: number; label?: string }) {
  const radius = (size - 16) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (value / 100) * circumference;
  const color = value >= 85 ? "#1a9c6b" : value >= 65 ? "#f5a623" : value >= 40 ? "#f97316" : "#ef4444";

  return (
    <div className="relative inline-flex flex-col items-center justify-center">
      <svg width={size} height={size} className="-rotate-90">
        <circle cx={size / 2} cy={size / 2} r={radius} fill="none" strokeWidth={12}
                className="stroke-slate-100 dark:stroke-navy-700" />
        <circle cx={size / 2} cy={size / 2} r={radius} fill="none" strokeWidth={12}
                stroke={color} strokeLinecap="round" strokeDasharray={circumference}
                strokeDashoffset={offset} style={{ transition: "stroke-dashoffset 0.8s ease" }} />
      </svg>
      <div className="absolute flex flex-col items-center">
        <span className="text-3xl font-bold">{value}</span>
        <span className="text-xs text-slate-400">/ 100</span>
      </div>
      {label && <span className="mt-2 text-sm text-slate-500 dark:text-slate-400">{label}</span>}
    </div>
  );
}
