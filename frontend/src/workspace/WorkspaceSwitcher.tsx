import { Check, ChevronsUpDown, Plus } from "lucide-react";
import { useCallback, useState } from "react";
import { Popover } from "@/renderers/shared/Popover";
import { useRoot } from "@/rootContext";
import { type StoredWorkspace, useStore } from "@/store";
import { listWorkspaces } from "./registry";
import { useSpec } from "./spec";

/** The current workspace, a list of every workspace on this device, and "New workspace". */
export function WorkspaceSwitcher() {
  const root = useRoot();
  const spec = useSpec();
  const store = useStore();
  const [anchor, setAnchor] = useState<HTMLButtonElement | null>(null);
  const [workspaces, setWorkspaces] = useState<StoredWorkspace[] | null>(null);
  const close = useCallback(() => setAnchor(null), []);

  if (!root) return <p className="px-4 py-3 text-xs text-muted">Saved on this device</p>;

  return (
    <div className="border-t border-line p-2">
      <button
        type="button"
        aria-haspopup="menu"
        aria-expanded={anchor !== null}
        onClick={(event) => {
          setAnchor(anchor ? null : event.currentTarget);
          void listWorkspaces().then(setWorkspaces);
        }}
        className="flex w-full items-center gap-2.5 rounded-lg px-2 py-2 text-left transition-colors hover:bg-subtle"
      >
        <Avatar name={spec.name} />
        <span className="min-w-0 flex-1">
          <span className="block truncate text-sm font-medium text-ink">{spec.name}</span>
          <span className="block text-xs text-muted">Switch workspace</span>
        </span>
        <ChevronsUpDown size={15} className="shrink-0 text-muted" aria-hidden />
      </button>

      {anchor && (
        <Popover anchor={anchor} onClose={close} className="w-64">
          <div role="menu" aria-label="Workspaces">
            <p className="px-2.5 pb-1 pt-2 text-[11px] font-medium uppercase tracking-wide text-muted">
              Your workspaces
            </p>
            {(workspaces ?? []).map((workspace) => {
              const current = workspace.workspaceId === store.workspaceId;
              return (
                <button
                  key={workspace.workspaceId}
                  type="button"
                  role="menuitemradio"
                  aria-checked={current}
                  onClick={() => {
                    close();
                    if (!current) root.switchTo(workspace.workspaceId);
                  }}
                  className="flex w-full items-center gap-2.5 rounded-sm px-2.5 py-2 text-left text-sm text-ink hover:bg-subtle"
                >
                  <Avatar name={workspace.name} small />
                  <span className="flex-1 truncate">{workspace.name}</span>
                  {current && <Check size={15} className="text-accent" aria-hidden />}
                </button>
              );
            })}
            {workspaces === null && <p className="px-2.5 py-2 text-sm text-muted">Loading…</p>}
            <div className="my-1 border-t border-line" />
            <button
              type="button"
              role="menuitem"
              onClick={() => {
                close();
                root.startOver();
              }}
              className="flex w-full items-center gap-2.5 rounded-sm px-2.5 py-2 text-left text-sm font-medium text-accent hover:bg-subtle"
            >
              <span className="grid h-6 w-6 place-items-center rounded-md border border-dashed border-[color:var(--accent)]">
                <Plus size={14} />
              </span>
              New workspace
            </button>
          </div>
        </Popover>
      )}
    </div>
  );
}

function Avatar({ name, small = false }: { name: string; small?: boolean }) {
  return (
    <span
      className={`grid shrink-0 place-items-center rounded-md bg-accent font-bold text-accent-fg ${small ? "h-6 w-6 text-xs" : "h-8 w-8 text-sm"}`}
    >
      {name.charAt(0).toUpperCase()}
    </span>
  );
}
