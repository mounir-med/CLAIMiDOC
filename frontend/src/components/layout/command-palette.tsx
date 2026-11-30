"use client";
import { Command } from "cmdk";
import * as LucideIcons from "lucide-react";
import { useTheme } from "next-themes";
import { useSession } from "next-auth/react";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { NAV_BY_ROLE, type Role } from "@/lib/roles";

export function CommandPalette() {
  const [open, setOpen] = useState(false);
  const router = useRouter();
  const { resolvedTheme, setTheme } = useTheme();
  const { data: session } = useSession();
  const role = (session?.user?.role as Role) || "assure";
  const nav = NAV_BY_ROLE[role] || [];

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key.toLowerCase() === "k" && (e.metaKey || e.ctrlKey)) {
        e.preventDefault();
        setOpen((o) => !o);
      }
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, []);

  const go = (href: string) => () => {
    setOpen(false);
    router.push(href);
  };

  const item = "flex cursor-pointer items-center gap-2 rounded-md px-3 py-2 text-sm aria-selected:bg-muted [&_svg]:h-4 [&_svg]:w-4";

  return (
    <Command.Dialog
      open={open}
      onOpenChange={setOpen}
      label="Palette de commandes"
      className="glass fixed left-1/2 top-[20%] z-50 w-[calc(100%-2rem)] max-w-lg -translate-x-1/2 overflow-hidden rounded-xl shadow-elev-3"
    >
      <Command.Input
        placeholder="Rechercher une page ou une action…"
        className="w-full border-b border-border bg-transparent px-4 py-3 text-sm outline-none"
      />
      <Command.List className="max-h-72 overflow-auto p-2">
        <Command.Empty className="p-4 text-center text-sm text-muted-foreground">Aucun résultat</Command.Empty>
        <Command.Group heading="Navigation" className="text-xs text-muted-foreground">
          {nav.map(({ href, label, icon }) => {
            const Icon = (LucideIcons as any)[icon] || LucideIcons.Circle;
            return (
              <Command.Item key={href} className={item} onSelect={go(href)}>
                <Icon />
                {label}
              </Command.Item>
            );
          })}
          <Command.Item className={item} onSelect={go("/design-system")}>
            <LucideIcons.Palette />
            Design system
          </Command.Item>
        </Command.Group>
        <Command.Group heading="Actions" className="text-xs text-muted-foreground">
          <Command.Item
            className={item}
            onSelect={() => {
              setTheme(resolvedTheme === "dark" ? "light" : "dark");
              setOpen(false);
            }}
          >
            <LucideIcons.Moon />
            Basculer le thème
          </Command.Item>
        </Command.Group>
      </Command.List>
    </Command.Dialog>
  );
}
