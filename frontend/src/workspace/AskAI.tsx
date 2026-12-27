import { Sparkles, WandSparkles } from "lucide-react";
import { type FormEvent, useCallback, useState } from "react";
import { changeByDescription } from "@/api/architect";
import { Button } from "@/design/Button";
import { errorMessage, toast } from "@/design/toast";
import { Popover } from "@/renderers/shared/Popover";
import { useStore } from "@/store";

const SUGGESTIONS = [
  "Add a way to track expenses by category",
  "Make it fun with XP and streaks",
  "Show this as a calendar",
  "Make it feel calm and minimal",
];

/** Reshape the app by asking: the Architect AI proposes a change, the store validates it. */
export function AskAI() {
  const store = useStore();
  const [anchor, setAnchor] = useState<HTMLButtonElement | null>(null);
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const close = useCallback(() => {
    if (!busy) setAnchor(null);
  }, [busy]);

  async function ask(instruction: string) {
    const spec = store.spec;
    if (!spec || !instruction.trim() || busy) return;
    setBusy(true);
    try {
      const result = await changeByDescription(spec, instruction.trim());
      store.changeSpec(result.spec, "ai");
      const removed = result.removedTypes.length ? ` (removed: ${result.removedTypes.join(", ")})` : "";
      toast(`✨ ${result.summary}${removed}`, { label: "Undo", run: () => store.undo() });
      setText("");
      setAnchor(null);
    } catch (error) {
      toast(errorMessage(error));
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <Button
        variant="primary"
        aria-haspopup="dialog"
        aria-expanded={anchor !== null}
        onClick={(event) => setAnchor(anchor ? null : event.currentTarget)}
        className="h-9 gap-2 rounded-full px-4 shadow-md"
      >
        <Sparkles size={15} /> Ask AI
      </Button>
      {anchor && (
        <Popover anchor={anchor} onClose={close} className="w-[min(26rem,calc(100vw-2rem))] p-3">
          <form
            role="dialog"
            aria-label="Ask AI to change your app"
            onSubmit={(event: FormEvent) => {
              event.preventDefault();
              void ask(text);
            }}
          >
            <p className="mb-2 text-sm font-medium text-ink">What should change?</p>
            <textarea
              autoFocus
              rows={3}
              value={text}
              disabled={busy}
              onChange={(event) => setText(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  void ask(text);
                }
              }}
              placeholder="e.g. Add a loyalty card for regular customers"
              className="w-full resize-none rounded-lg border border-line bg-canvas px-3 py-2 text-sm text-ink outline-none focus:border-[color:var(--accent)]"
            />
            {busy ? (
              <div className="mt-3 flex items-center gap-3 rounded-lg bg-accent-soft px-3 py-2.5 text-sm text-ink" aria-live="polite">
                <span className="h-4 w-4 animate-spin rounded-full border-2 border-[color:var(--accent)] border-t-transparent" />
                The Architect is redesigning your app…
              </div>
            ) : (
              <>
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {SUGGESTIONS.map((suggestion) => (
                    <button
                      key={suggestion}
                      type="button"
                      onClick={() => void ask(suggestion)}
                      className="rounded-full border border-line px-2.5 py-1 text-xs text-muted transition-colors hover:border-[color:var(--accent)] hover:text-ink"
                    >
                      {suggestion}
                    </button>
                  ))}
                </div>
                <Button type="submit" variant="primary" disabled={!text.trim()} className="mt-3 w-full">
                  <WandSparkles size={15} /> Change my app
                </Button>
              </>
            )}
          </form>
        </Popover>
      )}
    </>
  );
}
