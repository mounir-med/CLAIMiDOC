"use client";
import { ImagePlus, ZoomIn } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { Dialog, DialogContent } from "@/components/ui/dialog";
import { Skeleton } from "@/components/ui/skeleton";
import { api } from "@/lib/api";
import { damageSchema, type Damage } from "@/lib/schemas";
import { cn } from "@/lib/utils";
import { DamageResultCard } from "./damage-result-card";

type Item = { url: string; name: string; result?: Damage; pending: boolean };

export function PhotoDropzone({ claimRef }: { claimRef: string }) {
  const [items, setItems] = useState<Item[]>([]);
  const [over, setOver] = useState(false);
  const [zoom, setZoom] = useState<string | null>(null);

  async function upload(files: FileList | File[]) {
    for (const file of Array.from(files)) {
      const url = URL.createObjectURL(file);
      setItems((x) => [...x, { url, name: file.name, pending: true }]);
      try {
        const fd = new FormData(); fd.append("file", file);
        const res = damageSchema.parse(await api(`claims/${encodeURIComponent(claimRef)}/photos`, { method: "POST", body: fd }));
        setItems((x) => x.map((i) => (i.url === url ? { ...i, pending: false, result: res } : i)));
      } catch (e) {
        toast.error(e instanceof Error ? e.message : "Analyse impossible");
        setItems((x) => x.filter((i) => i.url !== url));
      }
    }
  }

  return (
    <div className="space-y-3">
      <label onDragOver={(e) => { e.preventDefault(); setOver(true); }} onDragLeave={() => setOver(false)} onDrop={(e) => { e.preventDefault(); setOver(false); void upload(e.dataTransfer.files); }}
        className={cn("flex cursor-pointer flex-col items-center gap-1 rounded-lg border-2 border-dashed border-border p-6 text-center text-sm transition-colors focus-within:ring-2 focus-within:ring-ring", over && "border-primary bg-primary/5")}>
        <ImagePlus className="h-6 w-6 text-primary" aria-hidden />
        <span className="font-medium">Glissez des photos ici</span><span className="text-xs text-muted-foreground">ou cliquez pour choisir (JPEG, PNG, WebP — 8 Mo max)</span>
        <input type="file" accept="image/jpeg,image/png,image/webp" multiple className="sr-only" onChange={(e) => e.target.files && void upload(e.target.files)} />
      </label>
      <div className="grid gap-3">{items.map((i) => (
        <div key={i.url} className="space-y-2 rounded-lg border border-border p-2">
          <button className="group relative block w-full overflow-hidden rounded-md" onClick={() => setZoom(i.url)} aria-label={`Agrandir ${i.name}`}>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={i.url} alt={i.name} className="h-32 w-full object-cover transition-transform group-hover:scale-105" />
            <ZoomIn className="absolute right-2 top-2 h-5 w-5 rounded bg-background/70 p-0.5" aria-hidden />
          </button>
          {i.pending ? <Skeleton className="h-24 w-full" /> : i.result && <DamageResultCard d={i.result} />}
        </div>))}</div>
      <Dialog open={!!zoom} onOpenChange={(o) => !o && setZoom(null)}>
        <DialogContent title="Photo" className="max-w-3xl">{/* eslint-disable-next-line @next/next/no-img-element */}{zoom && <img src={zoom} alt="Photo agrandie" className="max-h-[70vh] w-full rounded-md object-contain" />}</DialogContent>
      </Dialog>
    </div>
  );
}
