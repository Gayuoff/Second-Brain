import { useEffect, useState } from "react";
import { type Answers, buildWorkspace } from "@/api/onboarding";
import type { BuildResult } from "@/domain";

const DEBOUNCE_MS = 300;

/**
 * The workspace for the answers so far, rebuilt shortly after each change. Keeps showing the last
 * good result while a new one loads, so the preview never flashes empty.
 */
export function useLivePreview(answers: Answers, enabled: boolean) {
  const [result, setResult] = useState<BuildResult | null>(null);
  const [pending, setPending] = useState(false);
  const key = JSON.stringify(answers);

  useEffect(() => {
    if (!enabled) return;
    const controller = new AbortController();
    setPending(true);
    const timer = setTimeout(() => {
      buildWorkspace(JSON.parse(key) as Answers, controller.signal)
        .then(setResult)
        .catch((error: unknown) => {
          if (!controller.signal.aborted) console.warn("[preview]", error);
        })
        .finally(() => {
          if (!controller.signal.aborted) setPending(false);
        });
    }, DEBOUNCE_MS);
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [key, enabled]);

  return { result, pending };
}
