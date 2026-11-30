import { describe, expect, it } from "vitest";
import { humanError } from "./api";
import { loginSchema, workflowSchema } from "./schemas";
import { parseSSE } from "./utils";

describe("parseSSE", () => {
  it("découpe les évènements complets et garde le reste", () => {
    const { events, rest } = parseSSE('event: token\ndata: "a "\n\nevent: done\ndata: {"found":true}\n\nevent: tok');
    expect(events.map((e) => e.event)).toEqual(["token", "done"]);
    expect(rest).toBe("event: tok");
  });
});
describe("humanError", () => {
  it("affiche le 403 du serveur", () => expect(humanError(403, "Rôle non autorisé")).toContain("Rôle non autorisé"));
});
describe("schemas", () => {
  it("valide la connexion", () => {
    expect(loginSchema.safeParse({ username: "a", password: "x" }).success).toBe(false);
    expect(loginSchema.safeParse({ username: "gaspard", password: "motdepasse" }).success).toBe(true);
  });
  it("refuse un workflow sans statut", () => expect(workflowSchema.safeParse({}).success).toBe(false));
});
