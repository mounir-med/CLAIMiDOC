import type { Config } from "tailwindcss";
import animate from "tailwindcss-animate";

// Toutes les couleurs passent par les design tokens (variables CSS de globals.css).
const token = (name: string) => `hsl(var(--${name}) / <alpha-value>)`;

const config: Config = {
  darkMode: "class",
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        background: token("background"), foreground: token("foreground"), surface: token("surface"), "surface-2": token("surface-2"),
        border: token("border"), muted: token("muted"), "muted-foreground": token("muted-foreground"),
        primary: token("primary"), "primary-foreground": token("primary-foreground"),
        secondary: token("secondary"), "secondary-foreground": token("secondary-foreground"),
        success: token("success"), warning: token("warning"), danger: token("danger"), ring: token("ring"),
        "on-brand": token("on-brand"),
      },
      borderRadius: { sm: "var(--radius-sm)", md: "var(--radius-md)", lg: "var(--radius-lg)", xl: "var(--radius-xl)" },
      boxShadow: { "elev-1": "var(--shadow-1)", "elev-2": "var(--shadow-2)", "elev-3": "var(--shadow-3)" },
      fontFamily: { sans: ["var(--font-sans)", "system-ui", "sans-serif"], mono: ["var(--font-mono)", "ui-monospace", "monospace"] },
      backgroundImage: { "accent-gradient": "var(--gradient-accent)", "brand-gradient": "var(--gradient-brand)" },
    },
  },
  plugins: [animate],
};
export default config;
