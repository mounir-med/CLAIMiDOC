import type { NextConfig } from "next";

const config: NextConfig = {
  output: "standalone",
  reactStrictMode: true,
  // Aucune clé d'API n'est exposée au navigateur : FASTAPI_URL et AUTH_SECRET restent côté serveur.
  async headers() {
    return [{ source: "/(.*)", headers: [
      { key: "X-Frame-Options", value: "DENY" },
      { key: "X-Content-Type-Options", value: "nosniff" },
      { key: "Referrer-Policy", value: "same-origin" },
    ] }];
  },
  webpack: (cfg) => { cfg.resolve.alias.canvas = false; return cfg; },
};
export default config;
