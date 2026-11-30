"use client";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { api } from "@/lib/api";

// Désactive le pré-rendu statique car useQuery nécessite le client
export const dynamic = "force-dynamic";

type U = { id: string; username: string; role: string; active: boolean };
type S = { jti: string; user_id: string; created_at: string; revoked: boolean };
const ROLES = ["assure", "gestionnaire", "superviseur"];

export default function AdminPage() {
  const qc = useQueryClient();
  const users = useQuery({ queryKey: ["users"], queryFn: () => api<U[]>("admin/users") });
  const sessions = useQuery({ queryKey: ["sessions"], queryFn: () => api<S[]>("admin/sessions") });
  const setRole = useMutation({ mutationFn: ({ id, role }: { id: string; role: string }) => api(`admin/users/${id}/role`, { method: "POST", body: JSON.stringify({ role }) }),
    onSuccess: () => { toast.success("Rôle mis à jour"); void qc.invalidateQueries({ queryKey: ["users"] }); }, onError: (e) => toast.error(e.message) });
  const revoke = useMutation({ mutationFn: (jti: string) => api(`admin/sessions/${jti}/revoke`, { method: "POST" }),
    onSuccess: () => { toast.success("Session révoquée"); void qc.invalidateQueries({ queryKey: ["sessions"] }); }, onError: (e) => toast.error(e.message) });
  const forbidden = users.error?.message.startsWith("Action non autorisée");
  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <h1 className="text-2xl font-semibold tracking-tight">Administration</h1>
      {forbidden && <p role="alert" className="rounded-md border border-danger/30 bg-danger/10 p-3 text-sm text-danger">{users.error?.message}</p>}
      <Card><CardHeader><CardTitle>Utilisateurs et rôles</CardTitle></CardHeader><CardContent>
        {users.isLoading ? <Skeleton className="h-24 w-full" /> : (
          <table className="w-full text-sm"><tbody>{users.data?.map((u) => (
            <tr key={u.id} className="border-t border-border"><td className="py-2 font-medium">{u.username}</td>
              <td><label className="sr-only" htmlFor={`r-${u.id}`}>Rôle de {u.username}</label>
                <select id={`r-${u.id}`} value={u.role} onChange={(e) => setRole.mutate({ id: u.id, role: e.target.value })} className="h-8 rounded-md border border-border bg-surface px-2 text-sm">{ROLES.map((r) => <option key={r}>{r}</option>)}</select></td>
              <td><Badge tone={u.active ? "success" : "neutral"}>{u.active ? "actif" : "inactif"}</Badge></td></tr>))}</tbody></table>)}</CardContent></Card>
      <Card><CardHeader><CardTitle>Sessions</CardTitle></CardHeader><CardContent>
        {sessions.isLoading ? <Skeleton className="h-24 w-full" /> : (
          <table className="w-full text-sm"><tbody>{sessions.data?.slice(0, 20).map((s) => (
            <tr key={s.jti} className="border-t border-border"><td className="mono py-2">{s.jti.slice(0, 8)}…</td><td className="text-muted-foreground">{new Date(s.created_at).toLocaleString("fr-FR")}</td>
              <td>{s.revoked ? <Badge tone="danger">révoquée</Badge> : <Button size="sm" variant="outline" onClick={() => revoke.mutate(s.jti)}>Révoquer</Button>}</td></tr>))}</tbody></table>)}</CardContent></Card>
    </div>
  );
}
