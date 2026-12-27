import { clsx } from "clsx";
import { type CSSProperties, useEffect, useMemo, useRef } from "react";
import type { BuildResult, Style } from "@/domain";
import { Icon } from "@/design/Icon";
import { themeVars } from "@/design/tokens";
import { StoreProvider, WorkspaceStore } from "@/store";
import { StaticGrid } from "@/workspace/PageScreen";
import { applyStarter } from "@/workspace/starter";

interface MiniWorkspaceProps {
  result: BuildResult;
  /** Show the workspace in this style instead of its own. */
  style?: Style;
  /** How much to shrink the full-size workspace. */
  scale?: number;
  className?: string;
}

/**
 * A live, read-only miniature of a built workspace: the real renderers on its real starter data,
 * in its own theme. Nothing inside can be focused or clicked.
 */
export function MiniWorkspace({ result, style, scale = 0.5, className }: MiniWorkspaceProps) {
  const root = useRef<HTMLDivElement>(null);
  const theme = useMemo(
    () => ({ ...result.spec.theme, style: style ?? result.spec.theme.style }),
    [result, style],
  );
  const store = useMemo(() => {
    const preview = new WorkspaceStore({ workspaceId: "preview", actorId: "preview" });
    applyStarter(preview, { ...result, spec: { ...result.spec, theme } });
    return preview;
  }, [result, theme]);

  // React 18 has no `inert` prop; set it directly so nothing in the preview takes focus.
  useEffect(() => {
    root.current?.setAttribute("inert", "");
  }, []);

  const spec = store.spec;
  const page = spec?.pages[0];
  const vars = themeVars(theme, theme.mode === "dark") as CSSProperties;

  return (
    <div
      ref={root}
      aria-hidden
      className={clsx("pointer-events-none select-none overflow-hidden", className)}
      style={{ ...vars, background: "var(--canvas)", color: "var(--ink)", fontFamily: "var(--font)" }}
    >
      <div style={{ transform: `scale(${scale})`, transformOrigin: "top left", width: `${100 / scale}%` }}>
        <StoreProvider value={store}>
          <div className="flex items-center gap-2.5 border-b border-line bg-surface px-5 py-3">
            <span className="grid h-7 w-7 place-items-center rounded bg-accent text-sm font-bold text-accent-fg">
              {result.spec.name.charAt(0)}
            </span>
            <span className="font-heading text-base font-semibold">{result.spec.name}</span>
            <span className="ml-auto flex gap-4 text-xs text-muted">
              {spec?.pages.map((p) => (
                <span key={p.key} className="flex items-center gap-1.5">
                  <Icon name={p.icon} size={13} /> {p.title}
                </span>
              ))}
            </span>
          </div>
          <div className="p-4">{page && <StaticGrid page={page} />}</div>
        </StoreProvider>
      </div>
    </div>
  );
}
