import { format } from "date-fns";
import type { BuildResult, Interview } from "@/domain";
import { api } from "./client";

export type Answers = Record<string, string | string[]>;

export function fetchInterview(signal?: AbortSignal): Promise<Interview> {
  return api.get<Interview>("/api/onboarding/interview", signal);
}

/** A complete workspace for these answers, dated from the person's local today. */
export function buildWorkspace(answers: Answers, signal?: AbortSignal): Promise<BuildResult> {
  const today = format(new Date(), "yyyy-MM-dd");
  return api.post<BuildResult>("/api/onboarding/build", { answers, today }, signal);
}
