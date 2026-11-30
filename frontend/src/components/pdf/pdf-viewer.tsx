"use client";
import { ChevronLeft, ChevronRight } from "lucide-react";
import dynamic from "next/dynamic";
import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";

const Doc = dynamic(async () => {
  const m = await import("react-pdf");
  m.pdfjs.GlobalWorkerOptions.workerSrc = `https://cdnjs.cloudflare.com/ajax/libs/pdf.js/${m.pdfjs.version}/pdf.worker.min.mjs`;
  const Inner = ({ url, page, width, onLoad }: { url: string; page: number; width: number; onLoad: (n: number) => void }) => (
    <m.Document file={url} onLoadSuccess={(d) => onLoad(d.numPages)} loading={<Skeleton className="h-96 w-full" />} error={<p className="p-4 text-sm text-danger">Impossible d'afficher ce document (accès refusé ou introuvable).</p>}>
      <m.Page pageNumber={page} width={width} renderAnnotationLayer={false} />
    </m.Document>
  );
  return Inner;
}, { ssr: false, loading: () => <Skeleton className="h-96 w-full" /> });

export function PdfViewer({ docId, version, page, onPageChange }: { docId: string; version: string; page: number; onPageChange: (p: number) => void }) {
  const [pages, setPages] = useState(1);
  useEffect(() => setPages(1), [docId, version]);
  const url = `/api/proxy/documents/${encodeURIComponent(docId)}/${encodeURIComponent(version)}/file`; // cookie httpOnly : aucun jeton côté navigateur
  return (
    <div className="flex h-full flex-col">
      <div className="mono flex items-center justify-between border-b border-border px-3 py-2 text-xs">
        <span className="truncate">{docId} v{version}</span>
        <div className="flex items-center gap-1">
          <Button variant="ghost" size="icon" aria-label="Page précédente" disabled={page <= 1} onClick={() => onPageChange(page - 1)}><ChevronLeft /></Button>
          <span aria-live="polite">{page}/{pages}</span>
          <Button variant="ghost" size="icon" aria-label="Page suivante" disabled={page >= pages} onClick={() => onPageChange(page + 1)}><ChevronRight /></Button>
        </div>
      </div>
      <div className="flex-1 overflow-auto bg-muted p-3"><Doc url={url} page={page} width={420} onLoad={setPages} /></div>
    </div>
  );
}
