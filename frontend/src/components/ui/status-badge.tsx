import { AlertTriangle, CheckCircle2, CircleDashed, XCircle } from "lucide-react";
import { Badge } from "./badge";

const MAP = {
  en_cours: { tone: "primary", label: "En cours", Icon: CircleDashed },
  a_verifier: { tone: "warning", label: "À vérifier", Icon: AlertTriangle },
  valide: { tone: "success", label: "Validé", Icon: CheckCircle2 },
  anomalie: { tone: "danger", label: "Anomalie", Icon: XCircle },
} as const;

export function StatusBadge({ status }: { status: keyof typeof MAP }) {
  const { tone, label, Icon } = MAP[status];
  return <Badge tone={tone}><Icon className="h-3 w-3" aria-hidden />{label}</Badge>;
}
