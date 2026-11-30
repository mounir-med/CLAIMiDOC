import { describe, expect, it } from "vitest";
import { canUi, NAV_BY_ROLE, ROLE_HOME, ROUTE_ACCESS, type Role } from "./roles";

describe("roles", () => {
  describe("ROLE_HOME", () => {
    it("redirige assure vers /assure", () => {
      expect(ROLE_HOME.assure).toBe("/assure");
    });

    it("redirige gestionnaire vers /dashboard", () => {
      expect(ROLE_HOME.gestionnaire).toBe("/dashboard");
    });

    it("redirige superviseur vers /supervisor", () => {
      expect(ROLE_HOME.superviseur).toBe("/supervisor");
    });
  });

  describe("ROUTE_ACCESS", () => {
    it("assure accède uniquement à /assure", () => {
      expect(ROUTE_ACCESS.assure).toEqual(["/assure"]);
    });

    it("gestionnaire accède à dashboard, claims, evaluation", () => {
      expect(ROUTE_ACCESS.gestionnaire).toContain("/dashboard");
      expect(ROUTE_ACCESS.gestionnaire).toContain("/claims");
      expect(ROUTE_ACCESS.gestionnaire).toContain("/evaluation");
      expect(ROUTE_ACCESS.gestionnaire).not.toContain("/admin");
      expect(ROUTE_ACCESS.gestionnaire).not.toContain("/supervisor");
    });

    it("superviseur accède à tout", () => {
      expect(ROUTE_ACCESS.superviseur).toContain("/supervisor");
      expect(ROUTE_ACCESS.superviseur).toContain("/dashboard");
      expect(ROUTE_ACCESS.superviseur).toContain("/claims");
      expect(ROUTE_ACCESS.superviseur).toContain("/evaluation");
      expect(ROUTE_ACCESS.superviseur).toContain("/admin");
    });
  });

  describe("canUi", () => {
    it("assure peut ask et view_own_claims", () => {
      expect(canUi("assure", "ask")).toBe(true);
      expect(canUi("assure", "view_own_claims")).toBe(true);
    });

    it("assure ne peut pas admin", () => {
      expect(canUi("assure", "admin")).toBe(false);
      expect(canUi("assure", "eval_view")).toBe(false);
      expect(canUi("assure", "approve_request")).toBe(false);
    });

    it("gestionnaire peut la plupart des actions sauf admin", () => {
      expect(canUi("gestionnaire", "ask")).toBe(true);
      expect(canUi("gestionnaire", "analyze")).toBe(true);
      expect(canUi("gestionnaire", "view_claims")).toBe(true);
      expect(canUi("gestionnaire", "approve_request")).toBe(true);
      expect(canUi("gestionnaire", "eval_view")).toBe(true);
      expect(canUi("gestionnaire", "admin")).toBe(false);
    });

    it("superviseur peut toutes les actions", () => {
      expect(canUi("superviseur", "admin")).toBe(true);
      expect(canUi("superviseur", "approve_request")).toBe(true);
      expect(canUi("superviseur", "eval_view")).toBe(true);
    });

    it("rôle inconnu ne peut rien", () => {
      expect(canUi("unknown", "ask")).toBe(false);
      expect(canUi(undefined, "ask")).toBe(false);
      expect(canUi("", "ask")).toBe(false);
    });
  });

  describe("NAV_BY_ROLE", () => {
    it("assure a une seule entrée de menu", () => {
      expect(NAV_BY_ROLE.assure).toHaveLength(1);
      expect(NAV_BY_ROLE.assure[0].label).toBe("Assistant");
      expect(NAV_BY_ROLE.assure[0].href).toBe("/assure");
    });

    it("gestionnaire a 3 entrées sans admin", () => {
      expect(NAV_BY_ROLE.gestionnaire).toHaveLength(3);
      expect(NAV_BY_ROLE.gestionnaire.some((e) => e.label === "Administration")).toBe(false);
      expect(NAV_BY_ROLE.gestionnaire.some((e) => e.label === "Tableau de bord")).toBe(true);
      expect(NAV_BY_ROLE.gestionnaire.some((e) => e.label === "Évaluation")).toBe(true);
    });

    it("superviseur a 5 entrées incluant admin et supervision", () => {
      expect(NAV_BY_ROLE.superviseur).toHaveLength(5);
      expect(NAV_BY_ROLE.superviseur.some((e) => e.label === "Supervision")).toBe(true);
      expect(NAV_BY_ROLE.superviseur.some((e) => e.label === "Administration")).toBe(true);
    });
  });
});
