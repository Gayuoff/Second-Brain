import type { BuildResult } from "@/domain";
import type { WorkspaceStore } from "@/store";

/**
 * Loads a built workspace into an empty store: its spec, then its starter items and their links,
 * as one system batch (nothing to undo). Returns the new item id for each starter ref.
 */
export function applyStarter(store: WorkspaceStore, result: BuildResult): Map<string, string> {
  const ids = new Map<string, string>();
  store.initSpec(result.spec);
  store.transact(() => {
    for (const starter of result.items) {
      const item = store.create({
        type: starter.type,
        title: starter.title,
        data: starter.data as Record<string, unknown>,
        sample: true,
      });
      ids.set(starter.ref, item.id);
    }
    for (const starter of result.items) {
      for (const link of starter.links) {
        const from = ids.get(starter.ref);
        const to = ids.get(link.to);
        if (from && to) store.link(link.kind, from, to);
      }
    }
  }, "system");
  return ids;
}
