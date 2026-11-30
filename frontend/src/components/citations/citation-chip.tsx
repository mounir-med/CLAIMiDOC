"use client";
import * as HoverCard from "@radix-ui/react-hover-card";
import { FileText } from "lucide-react";
import type { Citation } from "@/lib/schemas";

/** Puce cliquable (article, page) avec aperçu de l'extrait EXACT au survol/focus. */
export function CitationChip({ c, onOpen }: { c: Citation; onOpen: (c: Citation) => void }) {
  return (
    <HoverCard.Root openDelay={120}>
      <HoverCard.Trigger asChild>
        <button onClick={() => onOpen(c)} className="inline-flex items-center gap-1 rounded-full border border-primary/30 bg-primary/10 px-2.5 py-0.5 text-xs font-medium text-primary transition-colors hover:bg-primary/20">
          <FileText className="h-3 w-3" aria-hidden />
          <span className="mono">{c.doc_id}</span>· p.{c.page}{c.article ? ` · art. ${c.article}` : ""}
        </button>
      </HoverCard.Trigger>
      <HoverCard.Portal>
        <HoverCard.Content side="top" sideOffset={6} className="glass z-50 w-80 rounded-lg p-3 shadow-elev-3">
          <p className="mono mb-1 text-xs text-muted-foreground">{c.doc_id} v{c.version} — page {c.page}{c.article ? `, article ${c.article}` : ""}</p>
          <blockquote className="mono max-h-40 overflow-auto whitespace-pre-wrap border-l-2 border-primary pl-2 text-xs">{c.extract}</blockquote>
        </HoverCard.Content>
      </HoverCard.Portal>
    </HoverCard.Root>
  );
}
