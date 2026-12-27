import type { Style, Theme } from "@/domain";

/** CSS custom properties consumed by tailwind.config.ts and index.css. */
export type TokenVars = Record<`--${string}`, string>;

interface Palette {
  canvas: string;
  surface: string;
  subtle: string;
  line: string;
  ink: string;
  muted: string;
}

/**
 * A style pack: everything about how a workspace looks and moves. Every block reads these tokens,
 * so a new pack restyles every scenario at once.
 */
interface StylePack {
  font: string;
  headingFont: string;
  headingWeight: string;
  motion: string;
  ease: string;
  radiusScale: number;
  shadow: string;
  light: Palette;
  dark: Palette;
}

const SANS = `"Inter", ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`;
const SERIF = `"Iowan Old Style", "Palatino Linotype", Palatino, "Book Antiqua", Georgia, serif`;
const ROUNDED = `ui-rounded, "SF Pro Rounded", "Nunito", "Segoe UI", system-ui, sans-serif`;
const DISPLAY = `"Segoe UI Black", "Arial Black", ui-sans-serif, system-ui, sans-serif`;

// Tints mix the accent into a base colour, so a pack can feel coloured rather than grey.
const tint = (base: string, percent: number) =>
  `color-mix(in oklab, var(--accent) ${percent}%, ${base})`;

const NEUTRAL_LIGHT: Palette = {
  canvas: "#f7f8fa",
  surface: "#ffffff",
  subtle: "#f1f3f6",
  line: "#e3e6eb",
  ink: "#111827",
  muted: "#6b7280",
};
const NEUTRAL_DARK: Palette = {
  canvas: "#0d0f13",
  surface: "#15181e",
  subtle: "#1c2028",
  line: "#2a2f39",
  ink: "#e8eaee",
  muted: "#9aa1ad",
};

const STYLES: Record<Style, StylePack> = {
  // Clean and focused: neutral greys, quick subtle motion.
  minimal: {
    font: SANS,
    headingFont: SANS,
    headingWeight: "600",
    motion: "150ms",
    ease: "cubic-bezier(0.2, 0, 0, 1)",
    radiusScale: 1,
    shadow: "0 1px 2px rgb(0 0 0 / 0.05)",
    light: NEUTRAL_LIGHT,
    dark: NEUTRAL_DARK,
  },
  // Warm, like paper and books: serif type, cream pages, slow gentle motion.
  library: {
    font: SANS,
    headingFont: SERIF,
    headingWeight: "600",
    motion: "260ms",
    ease: "cubic-bezier(0.4, 0, 0.2, 1)",
    radiusScale: 0.9,
    shadow: "0 1px 3px rgb(60 40 20 / 0.08), 0 6px 16px rgb(60 40 20 / 0.06)",
    light: {
      canvas: "#f5efe4",
      surface: "#fffcf6",
      subtle: "#efe6d6",
      line: "#e2d6c2",
      ink: "#2b2118",
      muted: "#7a6a58",
    },
    dark: {
      canvas: "#17130f",
      surface: "#201a14",
      subtle: "#2a221a",
      line: "#3a3026",
      ink: "#f1e7d8",
      muted: "#b3a28c",
    },
  },
  // Bright and friendly: rounded type and shapes, colour-tinted backgrounds, bouncy motion.
  playful: {
    font: ROUNDED,
    headingFont: ROUNDED,
    headingWeight: "700",
    motion: "240ms",
    ease: "cubic-bezier(0.34, 1.56, 0.64, 1)",
    radiusScale: 1.6,
    shadow: "0 2px 0 rgb(0 0 0 / 0.06), 0 8px 20px rgb(0 0 0 / 0.06)",
    light: { ...NEUTRAL_LIGHT, canvas: tint("#fbfaf8", 8), subtle: tint("#f4f2ee", 12) },
    dark: { ...NEUTRAL_DARK, canvas: tint("#0e0d12", 9), subtle: tint("#1d1b24", 14) },
  },
  // Bold, like a game: heavy display type, deep backgrounds, punchy motion, glows.
  arcade: {
    font: SANS,
    headingFont: DISPLAY,
    headingWeight: "800",
    motion: "120ms",
    ease: "cubic-bezier(0.2, 0, 0, 1)",
    radiusScale: 0.75,
    shadow: "0 0 0 1px color-mix(in oklab, var(--accent) 30%, transparent), 0 0 18px color-mix(in oklab, var(--accent) 22%, transparent)",
    light: { ...NEUTRAL_LIGHT, canvas: tint("#eef0f7", 6), line: "#c9cedb", ink: "#05070a" },
    dark: {
      canvas: "#07080d",
      surface: "#0f111a",
      subtle: "#171a27",
      line: tint("#262a3b", 25),
      ink: "#f4f6ff",
      muted: "#9aa3c2",
    },
  },
};

export const STYLE_KEYS = Object.keys(STYLES) as Style[];

const RADIUS_PX: Record<Theme["radius"], number> = { none: 0, sm: 4, md: 8, lg: 14 };
const DENSITY: Record<Theme["density"], number> = { compact: 0.85, comfortable: 1, spacious: 1.2 };

/** Spacing multiplier for a density. --pad is this many rem, --row-h 2.25x it. */
export function densityScale(density: Theme["density"]): number {
  return DENSITY[density];
}

/** Every visual token for a theme. Pure, so the same spec always looks the same. */
export function themeVars(theme: Theme, dark: boolean): TokenVars {
  const pack = STYLES[theme.style];
  const palette = dark ? pack.dark : pack.light;
  const density = DENSITY[theme.density];
  return {
    "--canvas": palette.canvas,
    "--surface": palette.surface,
    "--subtle": palette.subtle,
    "--line": palette.line,
    "--ink": palette.ink,
    "--muted": palette.muted,
    "--danger": dark ? "#f87171" : "#dc2626",
    "--accent": theme.accent,
    "--accent-fg": accentForeground(theme.accent),
    "--accent-soft": `color-mix(in oklab, var(--accent) ${dark ? 22 : 14}%, var(--surface))`,
    "--radius": `${Math.round(RADIUS_PX[theme.radius] * pack.radiusScale)}px`,
    "--shadow": pack.shadow,
    "--font": pack.font,
    "--heading-font": pack.headingFont,
    "--heading-weight": pack.headingWeight,
    "--motion": pack.motion,
    "--ease": pack.ease,
    "--pad": `${density}rem`,
    "--row-h": `${(2.25 * density).toFixed(3)}rem`,
  };
}

/** Readable text colour on top of the accent (WCAG relative luminance). */
export function accentForeground(hex: string): string {
  const channel = (offset: number) => {
    const c = parseInt(hex.slice(offset, offset + 2), 16) / 255;
    return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  };
  const luminance = 0.2126 * channel(1) + 0.7152 * channel(3) + 0.0722 * channel(5);
  return luminance > 0.4 ? "#0b0d10" : "#ffffff";
}
