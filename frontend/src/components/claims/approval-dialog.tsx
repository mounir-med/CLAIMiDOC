"use client";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";

/** Affiche le hash EXACT du contenu approuvé et exige de le confirmer (8 premiers caractères) : approbation explicite. */
export function ApprovalDialog({ open, onOpenChange, hash, amount, onConfirm }: { open: boolean; onOpenChange: (o: boolean) => void; hash: string; amount?: string; onConfirm: () => void }) {
  const [typed, setTyped] = useState("");
  const ok = typed.trim().toLowerCase() === hash.slice(0, 8);
  return (
    <Dialog open={open} onOpenChange={(o) => { onOpenChange(o); if (!o) setTyped(""); }}>
      <DialogContent title="Approuver ce brouillon ?" description="Vous engagez votre responsabilité de gestionnaire habilité. CLAIMiDOC ne paie jamais seul.">
        <div className="space-y-3 text-sm">
          {amount && <p>Remboursement proposé : <strong className="tabular-nums">{amount} €</strong> (calcul déterministe, hors IA).</p>}
          <div><p className="text-xs text-muted-foreground">Hash du contenu approuvé (SHA-256)</p><p className="mono break-all rounded-md bg-muted p-2">{hash}</p></div>
          <div><label htmlFor="confirm-hash" className="text-xs text-muted-foreground">Pour confirmer, saisissez les 8 premiers caractères du hash : <span className="mono">{hash.slice(0, 8)}</span></label>
            <Input id="confirm-hash" value={typed} onChange={(e) => setTyped(e.target.value)} className="mono mt-1" autoComplete="off" /></div>
          <p className="text-xs text-muted-foreground">Toute modification du brouillon invalide cette approbation.</p>
          <div className="flex justify-end gap-2"><Button variant="ghost" onClick={() => onOpenChange(false)}>Annuler</Button><Button onClick={onConfirm} disabled={!ok}>Confirmer l'approbation</Button></div>
        </div>
      </DialogContent>
    </Dialog>
  );
}
