import { Check, Circle, Loader2, X } from "lucide-react";
import { cn } from "@/lib/utils";

const STEPS = [["received", "Réception"], ["validation", "Validation des entrées"], ["analysis", "Analyse (RAG + historique)"], ["consistency", "Cohérence"], ["draft", "Brouillon"], ["approval", "Approbation humaine"], ["creation", "Création"], ["closed", "Clôture"]] as const;

export function WorkflowStepper({ timeline, awaiting }: { timeline: { step: string; status: string; note: string }[]; awaiting: boolean }) {
  const done = new Map(timeline.map((t) => [t.step, t]));
  return (
    <ol className="space-y-0" aria-label="Chronologie du workflow">{STEPS.map(([key, label], idx) => {
      const t = done.get(key); const current = awaiting && key === "approval" && !t;
      const failed = t?.status === "failed";
      return (
        <li key={key} className="relative flex gap-3 pb-5 last:pb-0">
          {idx < STEPS.length - 1 && <span className="absolute left-[11px] top-6 h-full w-px bg-border" aria-hidden />}
          <span className={cn("z-10 flex h-6 w-6 items-center justify-center rounded-full border", t && !failed ? "border-success bg-success text-primary-foreground" : failed ? "border-danger bg-danger text-primary-foreground" : current ? "border-warning bg-warning/20 text-warning" : "border-border bg-surface text-muted-foreground")}>
            {failed ? <X className="h-3 w-3" /> : t ? <Check className="h-3 w-3" /> : current ? <Loader2 className="h-3 w-3 animate-spin" /> : <Circle className="h-2 w-2" />}
          </span>
          <div><p className={cn("text-sm font-medium", !t && !current && "text-muted-foreground")}>{label}{current && " — en attente de votre décision"}</p>{t?.note && <p className="text-xs text-muted-foreground">{t.note}</p>}</div>
        </li>);
    })}</ol>
  );
}
