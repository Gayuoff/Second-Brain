import { clsx } from "clsx";
import { Check } from "lucide-react";
import type { BuildResult, Choice, Style } from "@/domain";
import { MiniWorkspace } from "./MiniWorkspace";

interface StylePickerProps {
  choices: Choice[];
  value: string | undefined;
  result: BuildResult | null;
  onChange: (style: string) => void;
  labelledBy: string;
}

/** The person's own workspace, live, in every style pack. Tapping one picks it. */
export function StylePicker({ choices, value, result, onChange, labelledBy }: StylePickerProps) {
  return (
    <div role="radiogroup" aria-labelledby={labelledBy} className="grid gap-4 sm:grid-cols-2">
      {choices.map((choice, index) => {
        const on = value === choice.key;
        return (
          <button
            key={choice.key}
            type="button"
            role="radio"
            aria-checked={on}
            aria-label={`${choice.label}: ${choice.description ?? ""}`}
            onClick={() => onChange(choice.key)}
            style={{ animationDelay: `${index * 70}ms` }}
            className={clsx(
              "group animate-rise overflow-hidden rounded-xl border-2 bg-surface text-left transition-[border-color,transform]",
              "hover:-translate-y-1",
              on ? "border-[color:var(--accent)] shadow-lg" : "border-line",
            )}
          >
            <div className="relative h-44 overflow-hidden border-b border-line bg-subtle">
              {result ? (
                <MiniWorkspace result={result} style={choice.key as Style} scale={0.3} className="h-full" />
              ) : (
                <div className="h-full animate-pulse" />
              )}
              {on && (
                <span className="absolute right-3 top-3 grid h-7 w-7 place-items-center rounded-full bg-accent text-accent-fg shadow">
                  <Check size={16} strokeWidth={3} />
                </span>
              )}
            </div>
            <div className="px-4 py-3">
              <span className="block font-medium text-ink">{choice.label}</span>
              <span className="block text-sm text-muted">{choice.description}</span>
            </div>
          </button>
        );
      })}
    </div>
  );
}
