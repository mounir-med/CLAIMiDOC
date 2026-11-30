"use client";
import { motion } from "framer-motion";
import { Clock, FolderOpen, Search, TrendingUp } from "lucide-react";
import Link from "next/link";
import { useMemo, useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { Input } from "@/components/ui/input";
import { StatCard } from "@/components/ui/stat-card";

// Désactive le pré-rendu statique
export const dynamic = "force-dynamic";
import { StatusBadge } from "@/components/ui/status-badge";
import { demoClaims, demoStats } from "@/lib/demo-data";

const FILTERS = [["all", "Tous"], ["en_cours", "En cours"], ["a_verifier", "À vérifier"], ["anomalie", "Anomalie"], ["valide", "Validé"]] as const;

export default function Dashboard() {
  const [q, setQ] = useState("");
  const [f, setF] = useState<(typeof FILTERS)[number][0]>("all");
  const rows = useMemo(() => demoClaims.filter((c) => (f === "all" || c.status === f) && `${c.id} ${c.policy} ${c.label}`.toLowerCase().includes(q.toLowerCase())), [q, f]);
  return (
    <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="mx-auto max-w-6xl space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-2">
        <div><h1 className="text-2xl font-semibold tracking-tight">Tableau de bord</h1>
          <p className="text-sm text-muted-foreground">Vue d'ensemble de vos dossiers.</p></div>
        <Badge tone="warning">Données de démonstration</Badge>
      </header>
      <section aria-label="Statistiques" className="grid gap-4 sm:grid-cols-3">
        {[<StatCard key="a" label="Dossiers en cours" value={String(demoStats.enCours)} icon={<FolderOpen className="h-4 w-4" />} />,
          <StatCard key="b" label="Temps moyen de traitement" value={`${demoStats.tempsMoyenJours} j`} hint="objectif interne : 10 j" icon={<Clock className="h-4 w-4" />} />,
          <StatCard key="c" label="Taux d'escalade" value={`${Math.round(demoStats.tauxEscalade * 100)} %`} icon={<TrendingUp className="h-4 w-4" />} />].map((c, i) => (
          <motion.div key={i} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.07 }}>{c}</motion.div>))}
      </section>
      <Card>
        <CardHeader className="gap-3 sm:flex-row sm:items-center sm:justify-between">
          <CardTitle>Dossiers</CardTitle>
          <div className="flex flex-wrap items-center gap-2">
            <div className="relative"><Search className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-muted-foreground" aria-hidden />
              <Input aria-label="Rechercher un dossier" placeholder="Rechercher…" className="pl-9" value={q} onChange={(e) => setQ(e.target.value)} /></div>
            <div role="group" aria-label="Filtrer par statut" className="flex flex-wrap gap-1">
              {FILTERS.map(([k, l]) => (
                <button key={k} aria-pressed={f === k} onClick={() => setF(k)} className="rounded-full border border-border px-3 py-1 text-xs aria-pressed:border-primary aria-pressed:bg-primary/10 aria-pressed:text-primary">{l}</button>))}
            </div>
          </div>
        </CardHeader>
        <CardContent>
          {rows.length === 0 ? <EmptyState icon={FolderOpen} title="Aucun dossier" hint="Modifiez la recherche ou le filtre." /> : (
            <div className="overflow-x-auto"><table className="w-full text-sm">
              <thead className="text-left text-xs text-muted-foreground"><tr><th className="py-2">Dossier</th><th>Contrat</th><th>Nature</th><th className="text-right">Montant</th><th>Statut</th></tr></thead>
              <tbody>{rows.map((c) => (
                <tr key={c.id} className="border-t border-border hover:bg-muted/50">
                  <td className="py-3"><Link href={`/claims/${c.id}`} className="mono font-medium text-primary hover:underline">{c.id}</Link></td>
                  <td className="mono">{c.policy}</td><td>{c.label}</td><td className="text-right tabular-nums">{c.amount} €</td><td><StatusBadge status={c.status} /></td>
                </tr>))}</tbody></table></div>)}
        </CardContent>
      </Card>
    </motion.div>
  );
}
