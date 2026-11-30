"use client";
import { AlertCircle } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { evalObserved as fallbackData } from "@/lib/eval-data";

// Désactive le pré-rendu statique car useQuery nécessite le client
export const dynamic = "force-dynamic";

const axis = { fontSize: 12, fill: "hsl(var(--muted-foreground))" };

type EvalSummary = {
  mode?: string;
  latency?: { medianMs: number; p95Ms: number };
  categories?: Array<{ name: string; total: number; passed: number; skipped: number }>;
  retrieval?: Array<{ config: string; ndcg5: number; mrr10: number }>;
  note?: string;
};

function fetchApi<T>(path: string): Promise<T> {
  return fetch(`/api/proxy/${path}`).then((r) => {
    if (!r.ok) throw new Error(`${r.status} ${r.statusText}`);
    return r.json();
  });
}

export default function EvaluationPage() {
  const { data, error, isLoading } = useQuery<EvalSummary>({
    queryKey: ["eval/summary"],
    queryFn: () => fetchApi("eval/summary"),
    retry: false,
  });

  // Si erreur 403, afficher message d'accès refusé
  if (error) {
    return (
      <div className="mx-auto max-w-2xl space-y-6">
        <div className="rounded-lg border border-danger/30 bg-danger/10 p-6 text-center">
          <AlertCircle className="mx-auto h-12 w-12 text-danger" aria-hidden />
          <h1 className="mt-4 text-xl font-semibold">Accès refusé</h1>
          <p className="mt-2 text-sm text-muted-foreground">
            {error instanceof Error && error.message.includes("403")
              ? "Vous n'avez pas les permissions nécessaires pour accéder à cette page."
              : `Erreur : ${error instanceof Error ? error.message : "Impossible de charger les données"}`}
          </p>
        </div>
      </div>
    );
  }

  // Données : API si disponible, sinon fallback démo
  const e = data?.mode ? data : fallbackData;
  const isFromApi = data?.mode !== undefined;
  const cats = (e.categories || []).map((c) => ({
    name: c.name,
    Réussis: c.passed,
    Ignorés: c.skipped,
    Échecs: c.total - c.passed - c.skipped,
  }));

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <header className="space-y-1">
        <h1 className="text-2xl font-semibold tracking-tight">Évaluation</h1>
        {isLoading ? (
          <Skeleton className="h-12 w-full" />
        ) : (
          <>
            <p className="text-sm text-muted-foreground">
              Résultats <strong>observés</strong> en mode {e.mode || "stub"} sur données synthétiques. Ce ne sont pas
              des garanties et ils ne mesurent pas la qualité de BGE-M3 ni de Qwen2.5-VL.
            </p>
            <div className="flex gap-2">
              <Badge tone="warning">Résultats observés</Badge>
              {e.latency && (
                <Badge>
                  Latence médiane {e.latency.medianMs} ms · p95 {e.latency.p95Ms} ms
                </Badge>
              )}
              {!isFromApi && <Badge tone="neutral">Données de démonstration (fallback)</Badge>}
              {data?.note && <Badge tone="neutral">{data.note}</Badge>}
            </div>
          </>
        )}
      </header>

      {isLoading ? (
        <div className="grid gap-4 lg:grid-cols-2">
          <Skeleton className="h-96 w-full" />
          <Skeleton className="h-96 w-full" />
        </div>
      ) : (
        <>
          <div className="grid gap-4 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>Scénarios par catégorie ({e.categories?.reduce((a, c) => a + c.total, 0) || 150})</CardTitle>
              </CardHeader>
              <CardContent className="h-72">
                <ResponsiveContainer>
                  <BarChart data={cats}>
                    <CartesianGrid stroke="hsl(var(--border))" vertical={false} />
                    <XAxis dataKey="name" tick={axis} />
                    <YAxis tick={axis} />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="Réussis" stackId="a" fill="hsl(var(--chart-2))" />
                    <Bar dataKey="Ignorés" stackId="a" fill="hsl(var(--chart-3))" />
                    <Bar dataKey="Échecs" stackId="a" fill="hsl(var(--chart-4))" />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
            <Card>
              <CardHeader>
                <CardTitle>Récupération : nDCG@5 / MRR@10 (hors-ligne)</CardTitle>
              </CardHeader>
              <CardContent className="h-72">
                <ResponsiveContainer>
                  <BarChart data={e.retrieval || []}>
                    <CartesianGrid stroke="hsl(var(--border))" vertical={false} />
                    <XAxis dataKey="config" tick={axis} />
                    <YAxis domain={[0, 1]} tick={axis} />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="ndcg5" name="nDCG@5" fill="hsl(var(--chart-1))" />
                    <Bar dataKey="mrr10" name="MRR@10" fill="hsl(var(--chart-2))" />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </div>
          <p className="text-xs text-muted-foreground">
            Les configurations « reranker initial » et « reranker adapté » ne sont pas encore mesurées : voir
            training/reranker/evaluate_reranker.py.
          </p>
        </>
      )}
    </div>
  );
}
