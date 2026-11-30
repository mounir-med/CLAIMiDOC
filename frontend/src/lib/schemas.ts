import { z } from "zod";

export const citationSchema = z.object({
  chunk_id: z.string(), doc_id: z.string(), version: z.string(), page: z.number(),
  article: z.string().nullable().optional(), extract: z.string(), niveau_acces: z.string(),
});
export type Citation = z.infer<typeof citationSchema>;

export const damageSchema = z.object({
  zones: z.array(z.string()), damage_type: z.string(), severity: z.string(), photo_quality: z.string(),
  confidence: z.number(), uncertainty: z.string(), clarification: z.string().nullable().optional(), disclaimer: z.string(),
});
export type Damage = z.infer<typeof damageSchema>;

export const checkSchema = z.object({ code: z.string(), status: z.enum(["ok", "warning", "anomaly"]), message: z.string() });
export const draftSchema = z.object({
  policy_id: z.string(), claim_ref: z.string(), summary: z.string(),
  breakdown: z.object({ eligible: z.string(), franchise: z.string(), plafond: z.string(), after_franchise: z.string(), result: z.string(), capped: z.boolean() }).nullable(),
  franchise_citations: z.array(citationSchema), exclusion_citations: z.array(citationSchema),
  anomalies: z.array(checkSchema), risk_score: z.number(), uncertainty: z.string(), recommendation: z.string(), escalation_required: z.boolean(),
});
export const workflowSchema = z.object({
  thread_id: z.string(), status: z.string(), awaiting_approval: z.boolean(),
  timeline: z.array(z.object({ step: z.string(), status: z.string(), note: z.string() })),
  errors: z.array(z.string()), draft: draftSchema.nullable(), draft_hash: z.string().nullable(),
  report: z.object({ checks: z.array(checkSchema), risk_score: z.number() }).nullable(), result: z.object({ request_id: z.string() }).nullable(),
});
export type Workflow = z.infer<typeof workflowSchema>;

export const loginSchema = z.object({
  username: z.string().min(2, "Identifiant requis"), password: z.string().min(8, "8 caractères minimum"),
});
