"use client";
import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

/** Jauge circulaire animée. `invert` : plus la valeur est haute, plus c'est mauvais (score de risque). */
export function Gauge({ value, label, invert = false, size = 96 }: { value: number; label: string; invert?: boolean; size?: number }) {
  const pct = Math.max(0, Math.min(1, value));
  const r = 40, c = 2 * Math.PI * r;
  const good = invert ? pct < 0.34 : pct >= 0.7;
  const mid = invert ? pct < 0.67 : pct >= 0.5;
  const tone = good ? "text-success" : mid ? "text-warning" : "text-danger";
  return (
    <div className="flex flex-col items-center gap-1" role="meter" aria-valuenow={Math.round(pct * 100)} aria-valuemin={0} aria-valuemax={100} aria-label={label}>
      <svg width={size} height={size} viewBox="0 0 100 100" className={cn("-rotate-90", tone)}>
        <circle cx="50" cy="50" r={r} fill="none" strokeWidth="9" className="stroke-muted" />
        <motion.circle cx="50" cy="50" r={r} fill="none" strokeWidth="9" strokeLinecap="round" stroke="currentColor" strokeDasharray={c}
          initial={{ strokeDashoffset: c }} animate={{ strokeDashoffset: c * (1 - pct) }} transition={{ duration: 0.9, ease: "easeOut" }} />
      </svg>
      <span className="-mt-[3.9rem] mb-8 text-lg font-semibold tabular-nums">{Math.round(pct * 100)}%</span>
      <span className="text-xs text-muted-foreground">{label}</span>
    </div>
  );
}
