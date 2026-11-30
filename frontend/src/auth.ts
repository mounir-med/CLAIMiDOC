import NextAuth from "next-auth";
import Credentials from "next-auth/providers/credentials";
import { loginSchema } from "@/lib/schemas";

const FASTAPI = process.env.FASTAPI_URL ?? "http://localhost:8000";

/** Session Auth.js en cookie httpOnly chiffré. Le jeton FastAPI reste dans ce cookie, jamais dans l'objet `session` renvoyé au navigateur. */
export const { handlers, auth, signIn, signOut } = NextAuth({
  session: { strategy: "jwt", maxAge: 60 * 60 },
  pages: { signIn: "/login" },
  providers: [
    Credentials({
      async authorize(raw) {
        const parsed = loginSchema.safeParse(raw);
        if (!parsed.success) return null;
        const res = await fetch(`${FASTAPI}/auth/login`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(parsed.data) });
        if (!res.ok) return null;
        const j = await res.json();
        return { id: j.username, name: j.username, role: j.role, accessToken: j.access_token } as never;
      },
    }),
  ],
  callbacks: {
    jwt({ token, user }) {
      if (user) { token.accessToken = (user as { accessToken: string }).accessToken; token.role = (user as { role: string }).role; }
      return token;
    },
    session({ session, token }) {
      // volontairement SANS accessToken
      (session.user as { role?: string }).role = token.role as string;
      return session;
    },
  },
});
