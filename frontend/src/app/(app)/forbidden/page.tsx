import { ShieldAlert } from "lucide-react";
import Link from "next/link";
import { auth } from "@/auth";
import { Button } from "@/components/ui/button";
import { ROLE_HOME, type Role } from "@/lib/roles";

export default async function ForbiddenPage() {
  const session = await auth();
  const role = (session?.user?.role as Role) || "assure";
  const homeUrl = ROLE_HOME[role] || "/login";

  return (
    <div className="flex min-h-[60vh] flex-col items-center justify-center gap-6 text-center">
      <ShieldAlert className="h-16 w-16 text-danger" aria-hidden />
      <div className="space-y-2">
        <h1 className="text-2xl font-semibold">Accès refusé</h1>
        <p className="text-muted-foreground">
          Vous n'avez pas les permissions nécessaires pour accéder à cette ressource.
        </p>
      </div>
      <Button asChild>
        <Link href={homeUrl}>Retour à l'accueil</Link>
      </Button>
    </div>
  );
}
