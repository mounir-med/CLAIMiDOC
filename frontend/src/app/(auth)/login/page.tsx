"use client";
import { ShieldCheck } from "lucide-react";
import { signIn } from "next-auth/react";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { loginSchema } from "@/lib/schemas";

export default function LoginPage() {
  const router = useRouter();
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [pending, setPending] = useState(false);

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.currentTarget));
    const parsed = loginSchema.safeParse(data);
    if (!parsed.success) {
      setErrors(Object.fromEntries(parsed.error.issues.map((i) => [String(i.path[0]), i.message])));
      return;
    }
    setErrors({}); setPending(true);
    const res = await signIn("credentials", { ...parsed.data, redirect: false });
    setPending(false);
    if (res?.error) {
      setErrors({ form: "Identifiant ou mot de passe incorrect." });
    } else {
      // Redirection vers la page d'accueil du rôle (relue depuis la session)
      router.push("/");
      router.refresh();
    }
  }

  return (
    <div className="grid min-h-screen lg:grid-cols-2">
      <section className="relative hidden flex-col justify-between overflow-hidden bg-brand-gradient p-12 text-on-brand lg:flex">
        <div className="text-xl font-semibold tracking-tight">CLAIMiDOC</div>
        <div className="max-w-md space-y-4">
          <h1 className="text-4xl font-semibold leading-tight tracking-tight">Des réponses sourcées. Des décisions qui restent humaines.</h1>
          <p className="text-on-brand/80">Contrats, photos et factures analysés avec citations vérifiables. Aucune demande de remboursement sans votre approbation explicite.</p>
        </div>
        <p className="text-xs text-on-brand/70">Données de démonstration synthétiques — aide à la décision, aucun montant garanti.</p>
      </section>
      <section className="flex items-center justify-center p-6">
        <form onSubmit={onSubmit} noValidate className="w-full max-w-sm space-y-5" aria-describedby={errors.form ? "form-error" : undefined}>
          <div className="space-y-1">
            <ShieldCheck className="h-8 w-8 text-primary" aria-hidden />
            <h2 className="text-2xl font-semibold tracking-tight">Connexion</h2>
            <p className="text-sm text-muted-foreground">Accédez à votre espace gestionnaire.</p>
          </div>
          <div className="space-y-2">
            <Label htmlFor="username">Identifiant</Label>
            <Input id="username" name="username" autoComplete="username" aria-invalid={!!errors.username} />
            {errors.username && <p role="alert" className="text-xs text-danger">{errors.username}</p>}
          </div>
          <div className="space-y-2">
            <Label htmlFor="password">Mot de passe</Label>
            <Input id="password" name="password" type="password" autoComplete="current-password" aria-invalid={!!errors.password} />
            {errors.password && <p role="alert" className="text-xs text-danger">{errors.password}</p>}
          </div>
          {errors.form && <p id="form-error" role="alert" className="rounded-md border border-danger/30 bg-danger/10 p-3 text-sm text-danger">{errors.form}</p>}
          <Button type="submit" className="w-full" size="lg" disabled={pending}>{pending ? "Connexion…" : "Se connecter"}</Button>
        </form>
      </section>
    </div>
  );
}
