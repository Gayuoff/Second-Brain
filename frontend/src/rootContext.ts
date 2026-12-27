import { createContext, useContext } from "react";

export interface RootActions {
  /** Leave this workspace (it stays on this device) and run the interview for a new one. */
  startOver: () => void;
  /** Open another workspace saved on this device. */
  switchTo: (workspaceId: string) => void;
}

export const RootContext = createContext<RootActions | null>(null);

/** Workspace-level actions, when the app runs inside Root (not in isolated tests). */
export function useRoot(): RootActions | null {
  return useContext(RootContext);
}
