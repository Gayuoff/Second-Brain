import type { Spec, Style } from "@/domain";

const TONE_TO_STYLE: Record<string, Style> = {
  professional: "minimal",
  calm: "library",
  playful: "playful",
  bold: "arcade",
};

interface StoredTheme extends Partial<Spec["theme"]> {
  tone?: string;
}

/**
 * Upgrades a spec stored in an older format to the current one, mirroring the backend's
 * Spec._upgrade. Format 1 → 2: theme.tone became theme.style, and theme.motivation was added.
 */
export function upgradeSpec(stored: Spec): Spec {
  const raw = stored as Omit<Spec, "formatVersion" | "theme"> & {
    formatVersion: number;
    theme: StoredTheme;
  };
  if (raw.formatVersion !== 1) return stored;
  const { tone, ...theme } = raw.theme;
  return {
    ...raw,
    formatVersion: 2,
    theme: {
      ...theme,
      style: theme.style ?? TONE_TO_STYLE[tone ?? ""] ?? "minimal",
      motivation: theme.motivation ?? "none",
    } as Spec["theme"],
  };
}
