"use client";
import { useMutation } from "@tanstack/react-query";
import { FileText, Play } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { ConsistencyList } from "@/components/claims/consistency-list";
import { DraftCard } from "@/components/claims/draft-card";
import { WorkflowStepper } from "@/components/claims/workflow-stepper";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { Skeleton } from "@/components/ui/skeleton";
import { api } from "@/lib/api";
import { workflowSchema, type Workflow } from "@/lib/schemas";

const DEMO = { number: "F-2026-0042", date: "2026-05-02", total_ttc: "556", lines: [
  { label: "Pare-chocs avant (remplacement)", quantity: "1", unit_price: "420", total: "420" },
  { label: "Main d'oeuvre (heure)", quantity: "2", unit_price: "68", total: "136" }] };

export function CasePanel({ claimRef }: { claimRef: string }) {
  const [policy, setPolicy] = useState("P-1001");
  const [damage, setDamage] = useState("bris_pare_chocs");
  const [date, setDate] = useState("2026-05-01");
  const [invoice, setInvoice] = useState(JSON.stringify(DEMO, null, 2));
  const [wf, setWf] = useState<Workflow | null>(null);

  const start = useMutation({
    mutationFn: async () => {
      let inv: unknown;
      try { inv = JSON.parse(invoice); } catch { throw new Error("Facture : JSON invalide"); }
      return workflowSchema.parse(await api("workflow/start", { method: "POST", body: JSON.stringify({ policy_id: policy, claim_ref: claimRef, claim_date: date, damage_type: damage, invoice: inv }) }));
    },
    onSuccess: setWf, onError: (e) => toast.error(e.message),
  });
  const decide = useMutation({
    mutationFn: async (d: "approve" | "reject" | "cancel") => workflowSchema.parse(await api(`workflow/${wf!.thread_id}/decision`, { method: "POST", body: JSON.stringify({ decision: d, draft_hash: wf!.draft_hash, confirm: d === "approve" }) })),
    onSuccess: (w) => { setWf(w); toast.success(w.status === "created" ? `Demande créée : ${w.result?.request_id}` : `Dossier : ${w.status}`); },
    onError: (e) => toast.error(e.message), // 403/409 du serveur affichés tels quels
  });
  const field = "mono h-9 w-full rounded-md border border-border bg-surface px-2 text-xs";
  return (
    <div className="space-y-4 p-4">
      <Card><CardHeader><CardTitle>Instruire le dossier {claimRef}</CardTitle></CardHeader>
        <CardContent className="space-y-3">
          <div className="grid grid-cols-3 gap-2">
            <label className="text-xs">Contrat<input className={field} value={policy} onChange={(e) => setPolicy(e.target.value)} /></label>
            <label className="text-xs">Date sinistre<input type="date" className={field} value={date} onChange={(e) => setDate(e.target.value)} /></label>
            <label className="text-xs">Nature<select className={field} value={damage} onChange={(e) => setDamage(e.target.value)}><option value="bris_pare_chocs">Bris de pare-chocs</option><option value="collision">Collision</option><option value="bris_glace">Bris de glace</option></select></label>
          </div>
          <label className="block text-xs">Facture (JSON — issue de l'extraction ou saisie)<textarea className="mono mt-1 h-32 w-full rounded-md border border-border bg-surface p-2 text-xs" value={invoice} onChange={(e) => setInvoice(e.target.value)} /></label>
          <Button onClick={() => start.mutate()} disabled={start.isPending}><Play />{start.isPending ? "Analyse…" : "Lancer l'analyse"}</Button>
        </CardContent></Card>
      {start.isPending && <Skeleton className="h-40 w-full" />}
      {!wf && !start.isPending && <EmptyState icon={FileText} title="Aucune analyse" hint="Ajoutez des photos puis lancez l'analyse : cohérence, brouillon et approbation humaine." />}
      {wf && (<>
        {wf.errors.length > 0 && <p role="alert" className="rounded-md border border-danger/30 bg-danger/10 p-3 text-sm text-danger">{wf.errors.join(" ; ")}</p>}
        {wf.report && <Card><CardHeader><CardTitle>Cohérence</CardTitle></CardHeader><CardContent><ConsistencyList checks={wf.report.checks} risk={wf.report.risk_score} /></CardContent></Card>}
        <DraftCard wf={wf} onDecision={(d) => decide.mutate(d)} busy={decide.isPending} />
        <Card><CardHeader><CardTitle>Chronologie</CardTitle></CardHeader><CardContent><WorkflowStepper timeline={wf.timeline} awaiting={wf.awaiting_approval} /></CardContent></Card>
      </>)}
    </div>
  );
}
