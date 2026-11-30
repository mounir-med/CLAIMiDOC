import { AlertTriangle } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Gauge } from "@/components/ui/gauge";
import type { Damage } from "@/lib/schemas";

export function DamageResultCard({ d }: { d: Damage }) {
  if (d.clarification)
    return (
      <div role="alert" className="flex gap-2 rounded-md border border-warning/40 bg-warning/10 p-3 text-sm">
        <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-warning" aria-hidden /><p><strong>Photo insuffisante ou analyse peu fiable.</strong> {d.clarification}</p>
      </div>
    );
  return (
    <div className="flex items-center gap-4 rounded-md bg-muted/50 p-3">
      <Gauge value={d.confidence} label="Confiance" size={80} />
      <div className="space-y-1 text-sm">
        <div className="flex flex-wrap gap-1">{d.zones.map((z) => <Badge key={z} tone="primary">{z}</Badge>)}</div>
        <p>Gravité apparente : <strong>{d.severity}</strong> · incertitude {d.uncertainty}</p>
        <p className="text-xs text-muted-foreground">{d.disclaimer}</p>
      </div>
    </div>
  );
}
