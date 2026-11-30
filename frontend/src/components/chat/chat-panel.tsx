"use client";
import { AnimatePresence, motion } from "framer-motion";
import { Send } from "lucide-react";
import { useRef, useState } from "react";
import { toast } from "sonner";
import { CitationChip } from "@/components/citations/citation-chip";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { humanError } from "@/lib/api";
import type { Citation } from "@/lib/schemas";
import { parseSSE } from "@/lib/utils";

type Msg = { role: "user" | "assistant"; text: string; citations?: Citation[]; found?: boolean };

export function ChatPanel({ onOpenCitation }: { onOpenCitation: (c: Citation) => void }) {
  const [msgs, setMsgs] = useState<Msg[]>([]);
  const [q, setQ] = useState("");
  const [busy, setBusy] = useState(false);
  const end = useRef<HTMLDivElement>(null);

  async function send(e: React.FormEvent) {
    e.preventDefault();
    const question = q.trim();
    if (question.length < 3 || busy) return;
    setQ(""); setBusy(true);
    setMsgs((m) => [...m, { role: "user", text: question }, { role: "assistant", text: "", citations: [] }]);
    try {
      const res = await fetch("/api/proxy/ask/stream", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ question }) });
      if (!res.ok || !res.body) {
        const detail = (await res.json().catch(() => ({}))).detail ?? res.statusText;
        throw new Error(humanError(res.status, String(detail)));
      }
      const reader = res.body.getReader(); const dec = new TextDecoder(); let buf = "";
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        buf += dec.decode(value, { stream: true });
        const { events, rest } = parseSSE(buf); buf = rest;
        for (const ev of events) {
          setMsgs((m) => {
            const copy = [...m]; const last = { ...copy[copy.length - 1] };
            if (ev.event === "citations") last.citations = JSON.parse(ev.data);
            if (ev.event === "token") last.text += JSON.parse(ev.data);
            if (ev.event === "done") last.found = JSON.parse(ev.data).found;
            copy[copy.length - 1] = last; return copy;
          });
          end.current?.scrollIntoView({ behavior: "smooth" });
        }
      }
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Erreur inattendue");
      setMsgs((m) => m.slice(0, -1));
    } finally { setBusy(false); }
  }

  return (
    <div className="flex h-full flex-col">
      <div className="flex-1 space-y-4 overflow-auto p-4" role="log" aria-live="polite" aria-label="Conversation">
        {msgs.length === 0 && <p className="mt-10 text-center text-sm text-muted-foreground">Posez une question sur les contrats, par exemple : « Quelle est la franchise en cas de bris de pare-chocs ? »</p>}
        <AnimatePresence initial={false}>{msgs.map((m, i) => (
          <motion.div key={i} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className={m.role === "user" ? "ml-auto max-w-[85%] rounded-lg bg-accent-gradient p-3 text-sm text-primary-foreground" : "max-w-[92%] space-y-2 rounded-lg border border-border bg-surface p-3 text-sm shadow-elev-1"}>
            {m.role === "assistant" && m.text === "" && busy && i === msgs.length - 1 ? (
              <span className="flex gap-1" aria-label="L'assistant écrit">{[0, 1, 2].map((d) => <motion.span key={d} className="h-2 w-2 rounded-full bg-muted-foreground" animate={{ opacity: [0.3, 1, 0.3] }} transition={{ repeat: Infinity, duration: 1, delay: d * 0.15 }} />)}</span>
            ) : <p className={m.found === false ? "text-muted-foreground" : ""}>{m.text}</p>}
            {m.citations && m.citations.length > 0 && <div className="flex flex-wrap gap-1.5 pt-1">{m.citations.map((c) => <CitationChip key={c.chunk_id} c={c} onOpen={onOpenCitation} />)}</div>}
          </motion.div>))}</AnimatePresence>
        <div ref={end} />
      </div>
      <form onSubmit={send} className="flex gap-2 border-t border-border p-3">
        <Input aria-label="Votre question" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Votre question…" maxLength={1000} />
        <Button type="submit" size="icon" aria-label="Envoyer" disabled={busy}><Send /></Button>
      </form>
    </div>
  );
}
