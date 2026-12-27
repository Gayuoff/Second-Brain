import { indexedDbPersistence, listStoredWorkspaces, type StoredWorkspace, WorkspaceStore } from "@/store";

const CURRENT_KEY = "sb:current-workspace";
const ACTOR = "local-user";

/** The workspace this browser last opened, or null before onboarding. */
export function currentWorkspaceId(): string | null {
  try {
    return localStorage.getItem(CURRENT_KEY);
  } catch {
    return null;
  }
}

export function setCurrentWorkspaceId(id: string | null): void {
  try {
    if (id) localStorage.setItem(CURRENT_KEY, id);
    else localStorage.removeItem(CURRENT_KEY);
  } catch {
    // Without storage the workspace still works for this session.
  }
}

/** A workspace's store, loaded from this device; in memory when the browser blocks IndexedDB. */
export async function openWorkspace(workspaceId: string): Promise<WorkspaceStore> {
  const options = { workspaceId, actorId: ACTOR };
  try {
    return await WorkspaceStore.open({ ...options, persistence: indexedDbPersistence() });
  } catch (error) {
    console.warn("[workspace] local storage unavailable; changes will not survive a reload", error);
    return new WorkspaceStore(options);
  }
}

/** The workspaces saved on this device; empty when the browser blocks storage. */
export async function listWorkspaces(): Promise<StoredWorkspace[]> {
  try {
    return await listStoredWorkspaces();
  } catch {
    return [];
  }
}
