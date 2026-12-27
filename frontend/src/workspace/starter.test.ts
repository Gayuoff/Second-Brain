import { describe, expect, it } from "vitest";
import type { BuildResult } from "@/domain";
import { WorkspaceStore } from "@/store";
import buildExample from "../../../shared/fixtures/build_example.json";
import { applyStarter } from "./starter";

const result = buildExample as unknown as BuildResult;

describe("applyStarter", () => {
  it("loads the spec, every starter item and every link, with nothing to undo", () => {
    const store = new WorkspaceStore({ workspaceId: "w", actorId: "u" });
    const ids = applyStarter(store, result);

    expect(store.spec).toEqual(result.spec);
    expect(ids.size).toBe(result.items.length);
    const links = result.items.reduce((n, item) => n + item.links.length, 0);
    const relations = new Set(
      [...ids.values()].flatMap((id) => store.relationsOf(id).map((r) => r.id)),
    );
    expect(relations.size).toBe(links);
    expect(store.history.canUndo).toBe(false);
  });

  it("marks starter items as samples and links each to the right item", () => {
    const store = new WorkspaceStore({ workspaceId: "w", actorId: "u" });
    const ids = applyStarter(store, result);
    const linked = result.items.find((item) => item.links.length > 0)!;
    const from = store.item(ids.get(linked.ref)!)!;
    expect(from.sample).toBe(true);
    const target = store.item(store.relationsOf(from.id)[0]!.toId)!;
    expect(target.id).toBe(ids.get(linked.links[0]!.to));
  });
});
