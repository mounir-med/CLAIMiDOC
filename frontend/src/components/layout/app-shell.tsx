"use client";
import * as LucideIcons from "lucide-react";
import { signOut, useSession } from "next-auth/react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ThemeToggle } from "@/components/ui/theme-toggle";
import { NAV_BY_ROLE, type Role } from "@/lib/roles";
import { cn } from "@/lib/utils";
import { CommandPalette } from "./command-palette";

export function AppShell({ children }: { children: React.ReactNode }) {
  const path = usePathname();
  const { data: session } = useSession();
  const role = (session?.user?.role as Role) || "assure";
  const username = session?.user?.name || "";
  const nav = NAV_BY_ROLE[role] || [];

  return (
    <div className="flex min-h-screen flex-col md:flex-row">
      <aside className="glass sticky top-0 z-30 flex shrink-0 items-center gap-1 border-b p-2 md:h-screen md:w-60 md:flex-col md:items-stretch md:gap-1 md:border-b-0 md:border-r md:p-4">
        <Link href="/" className="mr-2 flex items-center gap-2 px-2 text-lg font-semibold tracking-tight md:mb-6">
          <span className="h-7 w-7 rounded-md bg-accent-gradient shadow-elev-2" aria-hidden />
          CLAIMiDOC
        </Link>

        <nav aria-label="Navigation principale" className="flex flex-1 gap-1 overflow-x-auto md:flex-col">
          {nav.map(({ href, label, icon }) => {
            const Icon = (LucideIcons as any)[icon] || LucideIcons.Circle;
            const isActive = path === href || (href !== "/" && path.startsWith(href));
            return (
              <Link
                key={href}
                href={href}
                aria-current={isActive ? "page" : undefined}
                className={cn(
                  "flex items-center gap-2 rounded-md px-3 py-2 text-sm text-muted-foreground transition-colors hover:bg-muted hover:text-foreground aria-[current=page]:bg-primary/10 aria-[current=page]:text-primary"
                )}
              >
                <Icon className="h-4 w-4" aria-hidden />
                <span className="whitespace-nowrap">{label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="ml-auto flex items-center gap-1 md:ml-0 md:flex-col md:items-stretch">
          {/* Infos utilisateur */}
          {username && (
            <div className="hidden rounded-md border border-border bg-muted/50 px-3 py-2 md:block">
              <div className="text-xs text-muted-foreground">Connecté en tant que</div>
              <div className="text-sm font-medium">{username}</div>
              <Badge tone="primary" className="mt-1 text-xs">
                {role}
              </Badge>
            </div>
          )}

          <kbd className="mono hidden items-center gap-1 rounded-md border border-border px-2 py-1 text-muted-foreground md:flex">
            <LucideIcons.Search className="h-3 w-3" />
            Ctrl/⌘ K
          </kbd>

          <div className="flex items-center">
            <ThemeToggle />
            <Button
              variant="ghost"
              size="icon"
              aria-label="Se déconnecter"
              onClick={() => signOut({ callbackUrl: "/login" })}
            >
              <LucideIcons.LogOut />
            </Button>
          </div>
        </div>
      </aside>
      <main id="main" className="min-w-0 flex-1 p-4 md:p-8">
        {children}
      </main>
      <CommandPalette />
    </div>
  );
}
