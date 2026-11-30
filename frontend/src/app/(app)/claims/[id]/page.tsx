"use client";
import { FileText } from "lucide-react";
import { use, useState } from "react";
import { Panel, PanelGroup, PanelResizeHandle } from "react-resizable-panels";
import { ChatPanel } from "@/components/chat/chat-panel";
import { CasePanel } from "@/components/claims/case-panel";
import { PhotoDropzone } from "@/components/claims/photo-dropzone";
import { PdfViewer } from "@/components/pdf/pdf-viewer";
import { EmptyState } from "@/components/ui/empty-state";
import type { Citation } from "@/lib/schemas";

// Désactive le pré-rendu statique
export const dynamic = "force-dynamic";
import { useMediaQuery } from "@/lib/use-media-query";
import { cn } from "@/lib/utils";

export default function ClaimPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const desktop = useMediaQuery("(min-width: 1024px)");
  const [cite, setCite] = useState<Citation | null>(null);
  const [page, setPage] = useState(1);
  const [tab, setTab] = useState<"pieces" | "chat" | "pdf">("chat");
  const open = (c: Citation) => { setCite(c); setPage(c.page); setTab("pdf"); }; // la visionneuse s'ouvre à la bonne page

  const left = <div className="h-full overflow-auto p-4"><h2 className="mb-3 text-sm font-semibold">Pièces du dossier</h2><PhotoDropzone claimRef={id} /></div>;
  const center = <div className="grid h-full grid-rows-[minmax(0,1fr)] overflow-auto"><div className="flex h-full flex-col"><div className="min-h-[24rem] flex-1 border-b border-border"><ChatPanel onOpenCitation={open} /></div><CasePanel claimRef={id} /></div></div>;
  const right = cite ? <PdfViewer docId={cite.doc_id} version={cite.version} page={page} onPageChange={setPage} /> : <div className="p-4"><EmptyState icon={FileText} title="Aucun document ouvert" hint="Cliquez sur une citation dans la conversation pour ouvrir le contrat à la bonne page." /></div>;
  const shell = "h-[calc(100vh-4rem)] overflow-hidden rounded-xl border border-border bg-surface shadow-elev-2";

  if (!desktop)
    return (
      <div className={cn(shell, "flex flex-col")}>
        <div role="tablist" className="flex border-b border-border">{([["pieces", "Pièces"], ["chat", "Assistant"], ["pdf", "Document"]] as const).map(([k, l]) => (
          <button key={k} role="tab" aria-selected={tab === k} onClick={() => setTab(k)} className="flex-1 py-2 text-sm aria-selected:border-b-2 aria-selected:border-primary aria-selected:text-primary">{l}</button>))}</div>
        <div className="min-h-0 flex-1 overflow-auto">{tab === "pieces" ? left : tab === "chat" ? center : right}</div>
      </div>
    );
  return (
    <PanelGroup direction="horizontal" className={shell}>
      <Panel defaultSize={24} minSize={16}>{left}</Panel><PanelResizeHandle className="w-px bg-border transition-colors hover:bg-primary" />
      <Panel defaultSize={44} minSize={28}>{center}</Panel><PanelResizeHandle className="w-px bg-border transition-colors hover:bg-primary" />
      <Panel defaultSize={32} minSize={20}>{right}</Panel>
    </PanelGroup>
  );
}
