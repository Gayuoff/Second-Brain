import { describe, expect, it } from "vitest";
import type { Theme } from "@/domain";
import { accentForeground, STYLE_KEYS, themeVars } from "./tokens";

const base: Theme = {
  accent: "#6366f1",
  style: "minimal",
  motivation: "none",
  density: "comfortable",
  radius: "md",
  mode: "system",
};

describe("themeVars", () => {
  it("gives every style pack its own personality", () => {
    const looks = STYLE_KEYS.map((style) => JSON.stringify(themeVars({ ...base, style }, false)));
    expect(new Set(looks).size).toBe(STYLE_KEYS.length);

    const minimal = themeVars(base, false);
    const playful = themeVars({ ...base, style: "playful" }, false);
    expect(parseInt(playful["--radius"]!)).toBeGreaterThan(parseInt(minimal["--radius"]!));
    expect(playful["--canvas"]).toContain("var(--accent)");
    expect(themeVars({ ...base, style: "library" }, false)["--heading-font"]).toMatch(/serif/);
    expect(themeVars({ ...base, style: "arcade" }, false)["--heading-weight"]).toBe("800");
  });

  it("switches palettes for dark mode in every pack", () => {
    for (const style of STYLE_KEYS) {
      expect(themeVars({ ...base, style }, true)["--canvas"]).not.toBe(
        themeVars({ ...base, style }, false)["--canvas"],
      );
    }
  });

  it("scales spacing with density and keeps square corners square", () => {
    const compact = themeVars({ ...base, density: "compact" }, false);
    const spacious = themeVars({ ...base, density: "spacious" }, false);
    expect(parseFloat(compact["--row-h"]!)).toBeLessThan(parseFloat(spacious["--row-h"]!));
    expect(themeVars({ ...base, radius: "none", style: "playful" }, false)["--radius"]).toBe("0px");
  });
});

describe("accentForeground", () => {
  it("picks readable text for light and dark accents", () => {
    expect(accentForeground("#facc15")).toBe("#0b0d10");
    expect(accentForeground("#ffffff")).toBe("#0b0d10");
    expect(accentForeground("#1e3a8a")).toBe("#ffffff");
    expect(accentForeground("#6366f1")).toBe("#ffffff");
  });
});
