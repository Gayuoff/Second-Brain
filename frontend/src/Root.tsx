import { useCallback, useEffect, useMemo, useState } from "react";
import { App } from "./App";
import type { BuildResult } from "./domain";
import { Describe } from "./onboarding/Describe";
import { Onboarding } from "./onboarding/Onboarding";
import { type RootActions, RootContext } from "./rootContext";
import { newId, type WorkspaceStore } from "./store";
import { seedStudyHq, STUDY_HQ } from "./workspace/examples";
import { currentWorkspaceId, openWorkspace, setCurrentWorkspaceId } from "./workspace/registry";
import { applyStarter } from "./workspace/starter";

/** The sample workspace's id. Earlier versions of the app used it for every visitor. */
const SAMPLE_ID = "local-demo";

type Phase =
  | { kind: "loading" }
  | { kind: "onboarding" }
  | { kind: "guided" }
  | { kind: "app"; store: WorkspaceStore };

/** Opens the last workspace, or runs the first-run interview when there is none. */
export function Root() {
  const [phase, setPhase] = useState<Phase>({ kind: "loading" });

  useEffect(() => {
    let cancelled = false;
    const id = currentWorkspaceId();
    if (!id) {
      setPhase({ kind: "onboarding" });
      return;
    }
    void openWorkspace(id).then((store) => {
      if (!cancelled) setPhase(store.spec ? { kind: "app", store } : { kind: "onboarding" });
    });
    return () => {
      cancelled = true;
    };
  }, []);

  const complete = useCallback(async (result: BuildResult) => {
    const workspaceId = newId();
    const store = await openWorkspace(workspaceId);
    applyStarter(store, result);
    await store.flushed();
    setCurrentWorkspaceId(workspaceId);
    setPhase({ kind: "app", store });
  }, []);

  const openSample = useCallback(async () => {
    const store = await openWorkspace(SAMPLE_ID);
    store.initSpec(STUDY_HQ);
    if (store.isEmpty()) seedStudyHq(store);
    setCurrentWorkspaceId(SAMPLE_ID);
    setPhase({ kind: "app", store });
  }, []);

  const actions = useMemo<RootActions>(
    () => ({
      startOver: () => {
        setCurrentWorkspaceId(null);
        setPhase({ kind: "onboarding" });
      },
      switchTo: (workspaceId: string) => {
        void openWorkspace(workspaceId).then((store) => {
          if (!store.spec) return;
          setCurrentWorkspaceId(workspaceId);
          setPhase({ kind: "app", store });
        });
      },
    }),
    [],
  );

  return (
    <RootContext.Provider value={actions}>
      {phase.kind === "app" ? (
        <App key={phase.store.workspaceId} store={phase.store} />
      ) : phase.kind === "onboarding" ? (
        <Describe
          onBuilt={complete}
          onGuided={() => setPhase({ kind: "guided" })}
          onOpenSample={() => void openSample()}
        />
      ) : phase.kind === "guided" ? (
        <Onboarding onComplete={complete} onOpenSample={() => void openSample()} />
      ) : null}
    </RootContext.Provider>
  );
}
