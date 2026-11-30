import { redirect } from "next/navigation";
import { auth } from "@/auth";
import { ROLE_HOME, type Role } from "@/lib/roles";

export default async function Home() {
  const session = await auth();
  const role = session?.user?.role as Role | undefined;
  
  // Le middleware redirige déjà vers la page d'accueil du rôle,
  // mais on le fait aussi ici pour les cas où le middleware ne s'applique pas
  if (role && role in ROLE_HOME) {
    redirect(ROLE_HOME[role]);
  }
  
  // Par défaut (ne devrait jamais arriver grâce au middleware)
  redirect("/login");
}
