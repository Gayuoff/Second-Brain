import { clsx } from "clsx";
import { Check } from "lucide-react";
import type { Choice } from "@/domain";
import { Icon } from "@/design/Icon";

interface ChoiceGridProps {
  choices: Choice[];
  multi: boolean;
  value: string | string[] | undefined;
  onChange: (value: string | string[]) => void;
  labelledBy: string;
}

/** Big tappable cards for an interview question: radio cards, or checkbox cards when multi. */
export function ChoiceGrid({ choices, multi, value, onChange, labelledBy }: ChoiceGridProps) {
  const selected = Array.isArray(value) ? value : value ? [value] : [];
  const toggle = (key: string) => {
    if (!multi) return onChange(key);
    onChange(selected.includes(key) ? selected.filter((k) => k !== key) : [...selected, key]);
  };

  return (
    <div
      role={multi ? "group" : "radiogroup"}
      aria-labelledby={labelledBy}
      className={clsx("grid gap-3", choices.length > 3 && "sm:grid-cols-2")}
    >
      {choices.map((choice, index) => {
        const on = selected.includes(choice.key);
        return (
          <button
            key={choice.key}
            type="button"
            role={multi ? "checkbox" : "radio"}
            aria-checked={on}
            onClick={() => toggle(choice.key)}
            style={{ animationDelay: `${index * 40}ms` }}
            className={clsx(
              "group relative flex animate-rise items-center gap-4 rounded-lg border-2 bg-surface p-4 text-left",
              "transition-[border-color,background-color,transform] hover:-translate-y-0.5 active:translate-y-0",
              on ? "border-[color:var(--accent)] bg-accent-soft" : "border-line hover:border-[color:var(--muted)]",
            )}
          >
            {choice.icon && (
              <span
                className={clsx(
                  "grid h-11 w-11 shrink-0 place-items-center rounded-lg transition-colors",
                  on ? "bg-accent text-accent-fg" : "bg-subtle text-muted group-hover:text-ink",
                )}
              >
                <Icon name={choice.icon} size={20} />
              </span>
            )}
            <span className="min-w-0 flex-1">
              <span className="block font-medium text-ink">{choice.label}</span>
              {choice.description && (
                <span className="mt-0.5 block text-sm text-muted">{choice.description}</span>
              )}
            </span>
            <span
              aria-hidden
              className={clsx(
                "grid h-6 w-6 shrink-0 place-items-center border-2 transition-colors",
                multi ? "rounded-md" : "rounded-full",
                on ? "border-[color:var(--accent)] bg-accent text-accent-fg" : "border-line",
              )}
            >
              {on && <Check size={14} strokeWidth={3} />}
            </span>
          </button>
        );
      })}
    </div>
  );
}
