import { format } from "date-fns";
import type { Spec, StarterItem } from "@/domain";
import { api } from "./client";

export interface DescribeResult {
  spec: Spec;
  items: StarterItem[];
  /** "ai" when Gemini designed it; "template" when it fell back to the closest templates. */
  source: "ai" | "template";
  notes: string[];
}

export interface ChangeResult {
  spec: Spec;
  summary: string;
  removedTypes: string[];
}

/** An app designed by the Architect AI for what someone described in their own words. */
export function buildFromDescription(description: string): Promise<DescribeResult> {
  const today = format(new Date(), "yyyy-MM-dd");
  return api.post<DescribeResult>("/api/architect/build", { description, today });
}

/** The current app after a change someone asked for in their own words. */
export function changeByDescription(spec: Spec, instruction: string): Promise<ChangeResult> {
  return api.post<ChangeResult>("/api/architect/change", { spec, instruction });
}
