"use client";
import { Activity, AlertTriangle, BarChart3, Clock, FileSearch, Users } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { Skeleton } from "@/components/ui/skeleton";

// Désactive le pré-rendu statique car useQuery nécessite le client
export const dynamic = "force-dynamic";

type AuditEvent = { id: number; ts: string; user_id: string; action: string; claim_id: string | null; outcome: string };
type UserCount = { id: string; username: string; role: string; active: boolean };
type SessionCount = { jti: string; user_id: string; created_at: string; expires_at: string; revoked: boolean };

function fetchApi<T>(path: string): Promise<T> {
  return fetch(`/api/proxy/${path}`).then((r) => {
    if (!r.ok) throw new Error(`${r.status} ${r.statusText}`);
    return r.json();
  });
}

export default function SupervisorPage() {
  const { data: audit = [], isLoading: auditLoading } = useQuery<AuditEvent[]>({
    queryKey: ["admin/audit"],
    queryFn: () => fetchApi("admin/audit?limit=20"),
  });
  const { data: users = [] } = useQuery<UserCount[]>({
    queryKey: ["admin/users"],
    queryFn: () => fetchApi("admin/users"),
  });
  const { data: sessions = [] } = useQuery<SessionCount[]>({
    queryKey: ["admin/sessions"],
    queryFn: () => fetchApi("admin/sessions"),
  });

  const activeUsers = users.filter((u) => u.active).length;
  const activeSessions = sessions.filter((s) => !s.revoked).length;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-semibold">Supervision</h1>
        <p className="mt-1 text-muted-foreground">Vue d'ensemble de l'activité et des dossiers à traiter</p>
      </div>

      {/* KPI d'équipe (données de démonstration) */}
      <div className="grid gap-4 md:grid-cols-3">
        <Card className="p-4">
          <div className="flex items-center gap-3">
            <div className="rounded-lg bg-primary/10 p-3">
              <FileSearch className="h-5 w-5 text-primary" aria-hidden />
            </div>
            <div>
              <div className="text-sm text-muted-foreground">Dossiers en cours</div>
              <div className="text-2xl font-semibold">12</div>
            </div>
          </div>
          <Badge tone="neutral" className="mt-2">
            Données de démonstration
          </Badge>
        </Card>

        <Card className="p-4">
          <div className="flex items-center gap-3">
            <div className="rounded-lg bg-warning/10 p-3">
              <AlertTriangle className="h-5 w-5 text-warning" aria-hidden />
            </div>
            <div>
              <div className="text-sm text-muted-foreground">Taux d'escalade</div>
              <div className="text-2xl font-semibold">8%</div>
            </div>
          </div>
          <Badge tone="neutral" className="mt-2">
            Données de démonstration
          </Badge>
        </Card>

        <Card className="p-4">
          <div className="flex items-center gap-3">
            <div className="rounded-lg bg-success/10 p-3">
              <Clock className="h-5 w-5 text-success" aria-hidden />
            </div>
            <div>
              <div className="text-sm text-muted-foreground">Temps moyen</div>
              <div className="text-2xl font-semibold">2.4j</div>
            </div>
          </div>
          <Badge tone="neutral" className="mt-2">
            Données de démonstration
          </Badge>
        </Card>
      </div>

      {/* File d'escalade (démo) */}
      <Card className="p-6">
        <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold">
          <AlertTriangle className="h-5 w-5" aria-hidden />
          Dossiers à escalader
        </h2>
        <div className="space-y-2">
          <div className="flex items-center justify-between rounded-md border border-warning/30 bg-warning/5 p-3">
            <div>
              <div className="font-medium">D-42 — Alice Martin</div>
              <div className="text-xs text-muted-foreground">Montant : 3 200 € (seuil dépassé)</div>
            </div>
            <Button size="sm" asChild>
              <Link href="/claims/D-42">Instruire</Link>
            </Button>
          </div>
        </div>
        <Badge tone="neutral" className="mt-3">
          Données de démonstration
        </Badge>
      </Card>

      {/* Activité récente (vraies données d'audit) */}
      <Card className="p-6">
        <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold">
          <Activity className="h-5 w-5" aria-hidden />
          Activité récente
        </h2>
        {auditLoading ? (
          <div className="space-y-2">
            <Skeleton className="h-10 w-full" />
            <Skeleton className="h-10 w-full" />
            <Skeleton className="h-10 w-full" />
          </div>
        ) : audit.length === 0 ? (
          <EmptyState icon={Activity} title="Aucune activité" hint="L'historique d'audit apparaîtra ici." />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="border-b border-border">
                <tr className="text-left text-muted-foreground">
                  <th className="pb-2 font-medium">Heure</th>
                  <th className="pb-2 font-medium">Utilisateur</th>
                  <th className="pb-2 font-medium">Action</th>
                  <th className="pb-2 font-medium">Dossier</th>
                  <th className="pb-2 font-medium">Issue</th>
                </tr>
              </thead>
              <tbody>
                {audit.map((e) => (
                  <tr key={e.id} className="border-b border-border last:border-0">
                    <td className="py-2">{new Date(e.ts).toLocaleTimeString("fr-FR")}</td>
                    <td className="py-2">{e.user_id.substring(0, 8)}…</td>
                    <td className="py-2">{e.action}</td>
                    <td className="py-2">{e.claim_id || "—"}</td>
                    <td className="py-2">
                      <Badge tone={e.outcome === "ok" ? "success" : e.outcome === "forbidden" ? "danger" : "neutral"}>
                        {e.outcome}
                      </Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>

      {/* Sessions et rôles */}
      <Card className="p-6">
        <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold">
          <Users className="h-5 w-5" aria-hidden />
          Sessions et rôles
        </h2>
        <div className="flex gap-6">
          <div>
            <div className="text-sm text-muted-foreground">Utilisateurs actifs</div>
            <div className="text-2xl font-semibold">{activeUsers}</div>
          </div>
          <div>
            <div className="text-sm text-muted-foreground">Sessions ouvertes</div>
            <div className="text-2xl font-semibold">{activeSessions}</div>
          </div>
        </div>
        <Button variant="secondary" size="sm" className="mt-4" asChild>
          <Link href="/admin">Accéder à l'administration</Link>
        </Button>
      </Card>
    </div>
  );
}
