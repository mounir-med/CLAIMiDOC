import { Inbox } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { Gauge } from "@/components/ui/gauge";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { StatusBadge } from "@/components/ui/status-badge";
import { ThemeToggle } from "@/components/ui/theme-toggle";

const TOKENS = ["background", "surface", "surface-2", "muted", "primary", "secondary", "success", "warning", "danger"];

export default function DesignSystem() {
  return (
    <main id="main" className="mx-auto max-w-5xl space-y-10 p-6 md:p-10">
      <header className="flex items-center justify-between"><h1 className="text-3xl font-semibold tracking-tight">Design system</h1><ThemeToggle /></header>
      <section aria-labelledby="t"><h2 id="t" className="mb-3 font-semibold">Tokens de couleur</h2>
        <div className="grid grid-cols-3 gap-3 sm:grid-cols-5">{TOKENS.map((t) => (
          <div key={t} className="space-y-1"><div className="h-14 rounded-md border border-border shadow-elev-1" style={{ background: `hsl(var(--${t}))` }} /><p className="mono text-xs">--{t}</p></div>))}</div></section>
      <section aria-labelledby="ty"><h2 id="ty" className="mb-3 font-semibold">Typographie</h2>
        <p className="text-3xl font-semibold tracking-tight">Geist Sans — interface</p>
        <p className="mono mt-2 rounded-md bg-muted p-3">CG-TR-CONFORT · v2.0 · sha256:9f2c…e1a4 — Geist Mono pour identifiants, hashes et extraits</p></section>
      <section aria-labelledby="b" className="space-y-3"><h2 id="b" className="font-semibold">Boutons et champs</h2>
        <div className="flex flex-wrap gap-2"><Button>Primaire</Button><Button variant="secondary">Secondaire</Button><Button variant="outline">Contour</Button><Button variant="ghost">Fantôme</Button><Button variant="danger">Refuser</Button><Button disabled>Désactivé</Button></div>
        <Input placeholder="Champ de saisie" className="max-w-sm" /></section>
      <section aria-labelledby="bd" className="space-y-3"><h2 id="bd" className="font-semibold">Badges</h2>
        <div className="flex flex-wrap gap-2"><Badge>Neutre</Badge><Badge tone="primary">Primaire</Badge><StatusBadge status="valide" /><StatusBadge status="a_verifier" /><StatusBadge status="anomalie" /><StatusBadge status="en_cours" /></div></section>
      <section aria-labelledby="c" className="space-y-3"><h2 id="c" className="font-semibold">Cartes, jauges, états</h2>
        <div className="grid gap-4 sm:grid-cols-3">
          <Card><CardHeader><CardTitle>Carte</CardTitle></CardHeader><CardContent className="text-sm text-muted-foreground">Ombre douce, bordure fine, rayon cohérent.</CardContent></Card>
          <Card glass className="p-5"><p className="text-sm">Panneau verre (glassmorphism discret)</p></Card>
          <Card className="flex justify-around p-5"><Gauge value={0.86} label="Confiance" /><Gauge value={0.62} label="Risque" invert /></Card>
        </div>
        <div className="grid gap-4 sm:grid-cols-2"><div className="space-y-2"><Skeleton className="h-4 w-2/3" /><Skeleton className="h-4 w-full" /><Skeleton className="h-24 w-full" /></div>
          <EmptyState icon={Inbox} title="Aucune pièce" hint="Glissez une photo ou une facture pour démarrer." /></div></section>
    </main>
  );
}
