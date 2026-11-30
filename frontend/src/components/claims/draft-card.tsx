"use client";
import { CheckCircle2, XCircle } from "lucide-react";
import { useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { Workflow } from "@/lib/schemas";
import { ApprovalDialog } from "./approval-dialog";

export function DraftCard({ wf, onDecision, busy }: { wf: Workflow; onDecision: (d: "approve" | "reject" | "cancel") => void; busy: boolean }) {
  const d = wf.draft; const [open, setOpen] = useState(false);
  if (!d || !wf.draft_hash) return null;
  const b = d.breakdown;
  return (
    <Card glass>
      <CardHeader className="flex-row items-start justify-between gap-2">
        <div><CardTitle>Brouillon de demande — {d.claim_ref}</CardTitle><p className="mono text-xs text-muted-foreground">Contrat {d.policy_id}</p></div>
        {d.escalation_required && <Badge tone="warning">Escalade superviseur</Badge>}
      </CardHeader>
      <CardContent className="space-y-4 text-sm">
        <p>{d.summary}</p>
        {b ? (
          <dl className="mono grid grid-cols-[1fr_auto] gap-x-6 gap-y-1 rounded-md bg-muted/60 p-3">
            <dt>Montant éligible</dt><dd className="text-right tabular-nums">{b.eligible} €</dd>
            <dt>− Franchise</dt><dd className="text-right tabular-nums">{b.franchise} €</dd>
            <dt>Plafond</dt><dd className="text-right tabular-nums">{b.plafond} €</dd>
            <dt className="border-t border-border pt-1 font-semibold">Remboursement proposé{b.capped ? " (plafonné)" : ""}</dt><dd className="border-t border-border pt-1 text-right font-semibold tabular-nums">{b.result} €</dd>
          </dl>) : <p className="rounded-md border border-warning/40 bg-warning/10 p-3">Calcul impossible : règles de franchise/plafond introuvables. Instruction manuelle requise.</p>}
        <p><strong>Incertitude :</strong> {d.uncertainty}</p>
        <p><strong>Recommandation (aide à la décision) :</strong> {d.recommendation}</p>
        {wf.awaiting_approval && (
          <div className="flex flex-wrap gap-2 pt-1">
            <Button onClick={() => setOpen(true)} disabled={busy}><CheckCircle2 />Approuver…</Button>
            <Button variant="outline" onClick={() => onDecision("reject")} disabled={busy}><XCircle />Refuser</Button>
            <Button variant="ghost" onClick={() => onDecision("cancel")} disabled={busy}>Annuler</Button>
          </div>)}
        {wf.status === "created" && <Badge tone="success">Demande créée : {wf.result?.request_id}</Badge>}
        {["rejected", "cancelled", "creation_failed", "approval_invalid"].includes(wf.status) && <Badge tone="danger">Statut : {wf.status}</Badge>}
      </CardContent>
      <ApprovalDialog open={open} onOpenChange={setOpen} hash={wf.draft_hash} amount={b?.result} onConfirm={() => { setOpen(false); onDecision("approve"); }} />
    </Card>
  );
}
