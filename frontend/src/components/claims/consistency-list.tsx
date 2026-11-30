import { AlertOctagon, AlertTriangle, CheckCircle2 } from "lucide-react";
import { Gauge } from "@/components/ui/gauge";

type Check = { code: string; status: "ok" | "warning" | "anomaly"; message: string };
const ICON = { ok: <CheckCircle2 className="h-4 w-4 text-success" aria-label="Conforme" />, warning: <AlertTriangle className="h-4 w-4 text-warning" aria-label="À vérifier" />, anomaly: <AlertOctagon className="h-4 w-4 text-danger" aria-label="Anomalie" /> };

export function ConsistencyList({ checks, risk }: { checks: Check[]; risk: number }) {
  return (
    <div className="flex flex-col gap-4 sm:flex-row sm:items-start">
      <Gauge value={risk / 100} label="Score de risque (indicatif)" invert />
      <ul className="flex-1 space-y-2 text-sm">{checks.map((c, i) => <li key={i} className="flex gap-2">{ICON[c.status]}<span>{c.message}</span></li>)}</ul>
    </div>
  );
}
