"use client";
import { FileText, Folder, Receipt } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Panel, PanelGroup, PanelResizeHandle } from "react-resizable-panels";
import { ChatPanel } from "@/components/chat/chat-panel";
import { PdfViewer } from "@/components/pdf/pdf-viewer";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { Skeleton } from "@/components/ui/skeleton";
import type { Citation } from "@/lib/schemas";

// Désactive le pré-rendu statique car useQuery nécessite le client
export const dynamic = "force-dynamic";

type UserInfo = { username: string; role: string; policy_id: string | null };
type Claim = { claim_id: string; date: string; status: string; amount: number; label: string };
type Document = { doc_id: string; version: string; famille: string; titre: string; niveau_acces: string };

function fetchApi<T>(path: string): Promise<T> {
  return fetch(`/api/proxy/${path}`).then((r) => {
    if (!r.ok) throw new Error(`${r.status} ${r.statusText}`);
    return r.json();
  });
}

function StatusBadge({ status }: { status: string }) {
  const tone = status === "cloture" ? "success" : status === "en_cours" ? "warning" : "neutral";
  const label = { cloture: "Clôturé", en_cours: "En cours", attente: "En attente" }[status] || status;
  return <Badge tone={tone}>{label}</Badge>;
}

export default function AssurePage() {
  const [cite, setCite] = useState<Citation | null>(null);
  const [page, setPage] = useState(1);

  const { data: user } = useQuery<UserInfo>({ queryKey: ["me"], queryFn: () => fetchApi("me") });
  const { data: claims = [], isLoading: claimsLoading } = useQuery<Claim[]>({
    queryKey: ["me/claims"],
    queryFn: () => fetchApi("me/claims"),
  });
  const { data: docs = [], isLoading: docsLoading } = useQuery<Document[]>({
    queryKey: ["documents"],
    queryFn: () => fetchApi("documents"),
  });

  const openCitation = (c: Citation) => {
    setCite(c);
    setPage(c.page);
  };

  return (
    <div className="space-y-6">
      {/* Bandeau d'accueil */}
      <div className="rounded-lg border border-border bg-surface p-6 shadow-elev-1">
        <h1 className="text-2xl font-semibold">Bonjour {user?.username || ""}</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Contrat : <span className="font-medium text-foreground">{user?.policy_id || "Non associé"}</span>
        </p>
        <div className="mt-4 rounded-md bg-warning/10 p-3 text-sm text-warning-foreground">
          <strong>Rappel :</strong> Les réponses fournies par l'assistant sont une aide à la décision. Elles ne constituent pas un avis contractuel.
        </div>
      </div>

      {/* Assistant documentaire (2 panneaux redimensionnables) */}
      <div className="h-[600px] overflow-hidden rounded-xl border border-border bg-surface shadow-elev-2">
        <PanelGroup direction="horizontal">
          <Panel defaultSize={50} minSize={30}>
            <div className="h-full overflow-auto p-4">
              <h2 className="mb-3 text-sm font-semibold">Conversation</h2>
              <ChatPanel onOpenCitation={openCitation} />
            </div>
          </Panel>
          <PanelResizeHandle className="w-px bg-border hover:bg-primary" />
          <Panel defaultSize={50} minSize={30}>
            <div className="h-full overflow-auto p-4">
              <h2 className="mb-3 text-sm font-semibold">Document</h2>
              {cite ? (
                <PdfViewer docId={cite.doc_id} version={cite.version} page={page} onPageChange={setPage} />
              ) : (
                <EmptyState
                  icon={FileText}
                  title="Aucun document ouvert"
                  hint="Cliquez sur une citation dans la conversation pour afficher le document."
                />
              )}
            </div>
          </Panel>
        </PanelGroup>
      </div>

      {/* Carte Mes documents */}
      <Card className="p-6">
        <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold">
          <Folder className="h-5 w-5" aria-hidden />
          Mes documents
        </h2>
        {docsLoading ? (
          <div className="space-y-2">
            <Skeleton className="h-12 w-full" />
            <Skeleton className="h-12 w-full" />
          </div>
        ) : docs.length === 0 ? (
          <EmptyState icon={FileText} title="Aucun document" hint="Vos documents contractuels apparaîtront ici." />
        ) : (
          <div className="space-y-2">
            {docs.map((doc) => (
              <div
                key={`${doc.doc_id}@${doc.version}`}
                className="flex items-center justify-between rounded-md border border-border p-3 hover:bg-muted"
              >
                <div className="flex items-center gap-3">
                  <FileText className="h-5 w-5 text-muted-foreground" aria-hidden />
                  <div>
                    <div className="text-sm font-medium">{doc.titre}</div>
                    <div className="text-xs text-muted-foreground">{doc.doc_id} v{doc.version}</div>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <Badge tone="neutral">{doc.famille}</Badge>
                  <Badge tone={doc.niveau_acces === "public" ? "success" : "neutral"}>{doc.niveau_acces}</Badge>
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>

      {/* Carte Mes sinistres */}
      <Card className="p-6">
        <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold">
          <Receipt className="h-5 w-5" aria-hidden />
          Mes sinistres
        </h2>
        {claimsLoading ? (
          <div className="space-y-2">
            <Skeleton className="h-16 w-full" />
            <Skeleton className="h-16 w-full" />
          </div>
        ) : claims.length === 0 ? (
          <EmptyState icon={Receipt} title="Aucun sinistre" hint="Votre historique de sinistres apparaîtra ici." />
        ) : (
          <div className="space-y-2">
            {claims.map((claim) => (
              <div key={claim.claim_id} className="flex items-center justify-between rounded-md border border-border p-4">
                <div>
                  <div className="font-medium">{claim.label}</div>
                  <div className="mt-1 text-xs text-muted-foreground">
                    {claim.claim_id} · {new Date(claim.date).toLocaleDateString("fr-FR")}
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  <div className="text-right">
                    <div className="font-semibold">{claim.amount.toFixed(2)} €</div>
                  </div>
                  <StatusBadge status={claim.status} />
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}
