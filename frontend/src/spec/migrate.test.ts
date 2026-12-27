import { describe, expect, it } from "vitest";
import type { Spec } from "@/domain";
import { STUDY_HQ } from "@/workspace/examples";
import { upgradeSpec } from "./migrate";
import { checkSpec } from "./validate";

describe("upgradeSpec", () => {
  it("upgrades format 1 (tone) to format 2 (style + motivation)", () => {
    const { style: _style, motivation: _motivation, ...theme } = STUDY_HQ.theme;
    const stored = { ...STUDY_HQ, formatVersion: 1, theme: { ...theme, tone: "calm" } };
    const upgraded = upgradeSpec(stored as unknown as Spec);
    expect(upgraded.formatVersion).toBe(2);
    expect(upgraded.theme).toEqual({ ...theme, style: "library", motivation: "none" });
    expect("tone" in upgraded.theme).toBe(false);
    expect(checkSpec(upgraded)).toEqual([]);
  });

  it("leaves current specs untouched", () => {
    expect(upgradeSpec(STUDY_HQ)).toBe(STUDY_HQ);
  });
});
