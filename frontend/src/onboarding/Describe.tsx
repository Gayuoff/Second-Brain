import { ArrowRight, Brain, Check, Undo2, WandSparkles, WifiOff } from "lucide-react";
import { clsx } from "clsx";
import { type FormEvent, useEffect, useState } from "react";
import { buildFromDescription, type DescribeResult } from "@/api/architect";
import type { BuildResult } from "@/domain";
import { Button } from "@/design/Button";
import { useApplyTheme, useColorMode } from "@/design/colorMode";
import { Icon } from "@/design/Icon";
import { errorMessage } from "@/design/toast";
import buildExample from "../../../shared/fixtures/build_example.json";
import buildFitness from "../../../shared/fixtures/build_fitness.json";
import { MiniWorkspace } from "./MiniWorkspace";
import { ONBOARDING_THEME } from "./Onboarding";

/** Real multi-area workspaces built by the backend, shown live in the hero. */
const SHOWCASE = [buildExample, buildFitness] as unknown as BuildResult[];

/** Parts of a life. Pick several: they all go into one connected workspace. */
const AREAS = [
  { key: "studies", label: "Studies", icon: "graduation-cap", color: "#6366f1",
    phrase: "my studies: lessons, assignments and exam dates" },
  { key: "money", label: "Money", icon: "wallet", color: "#10b981",
    phrase: "my money: expenses by category, a monthly budget and savings" },
  { key: "reading", label: "Reading", icon: "book-open", color: "#b45309",
    phrase: "books I'm reading and want to read, with notes and favourite quotes" },
  { key: "fitness", label: "Fitness", icon: "dumbbell", color: "#f97316",
    phrase: "workouts and fitness goals" },
  { key: "work", label: "Work & projects", icon: "briefcase", color: "#0ea5e9",
    phrase: "work tasks and side projects" },
  { key: "habits", label: "Habits & goals", icon: "target", color: "#8b5cf6",
    phrase: "daily habits and personal goals with streaks" },
  { key: "health", label: "Health", icon: "heart-pulse", color: "#14b8a6",
    phrase: "health: medicines, appointments and readings" },
  { key: "home", label: "Home & family", icon: "house", color: "#ec4899",
    phrase: "home and family: chores, groceries and family plans" },
  { key: "skills", label: "Learning a skill", icon: "lightbulb", color: "#eab308",
    phrase: "learning a new skill: courses and practice sessions" },
  { key: "journal", label: "Journal & ideas", icon: "notebook-pen", color: "#64748b",
    phrase: "a journal for thoughts and ideas" },
];

const PRESETS = [
  { name: "Student life", who: "a university student", areas: ["studies", "money", "reading", "habits"] },
  { name: "Young professional", who: "a young professional", areas: ["work", "money", "fitness", "journal"] },
  { name: "Busy parent", who: "a working parent", areas: ["home", "health", "money", "work"] },
];

const STEPS = [
  "Reading what you need…",
  "Designing a space for each part of your life…",
  "Choosing the right views for each…",
  "Bringing it together on your Home page…",
  "Writing realistic starter data…",
  "Picking a look that fits you…",
  "Checking everything works…",
  "Almost there, adding the finishing touches…",
];

function describeLife(areas: string[], who: string, extra: string): string {
  const phrases = AREAS.filter((a) => areas.includes(a.key)).map((a) => a.phrase);
  return [
    `I want one workspace for my whole life${who ? `. I'm ${who}` : ""}.`,
    phrases.length ? `It should cover: ${phrases.join("; ")}.` : "",
    extra.trim(),
    "Bring everything together on a Home page, with a page for each part.",
  ]
    .filter(Boolean)
    .join(" ");
}

interface DescribeProps {
  onBuilt: (result: DescribeResult) => Promise<void> | void;
  onGuided: () => void;
  onOpenSample: () => void;
}

/** The front door: pick the parts of your life, add anything in your own words, get one workspace. */
export function Describe({ onBuilt, onGuided, onOpenSample }: DescribeProps) {
  const { dark } = useColorMode("system");
  useApplyTheme(ONBOARDING_THEME, dark);
  const [areas, setAreas] = useState<string[]>([]);
  const [extra, setExtra] = useState("");
  const [building, setBuilding] = useState<string[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [showcase, setShowcase] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => setShowcase((i) => (i + 1) % SHOWCASE.length), 7000);
    return () => clearInterval(timer);
  }, []);

  const toggle = (key: string) =>
    setAreas((current) => (current.includes(key) ? current.filter((k) => k !== key) : [...current, key]));

  async function build(chosen: string[], who: string, words: string) {
    if (chosen.length === 0 && !words.trim()) return;
    setError(null);
    setBuilding(chosen.length ? AREAS.filter((a) => chosen.includes(a.key)).map((a) => a.label) : [words.trim()]);
    try {
      await onBuilt(await buildFromDescription(describeLife(chosen, who, words)));
    } catch (failure) {
      setError(errorMessage(failure));
      setBuilding(null);
    }
  }

  if (building) return <BuildShow parts={building} />;

  const live = SHOWCASE[showcase]!;
  const ready = areas.length > 0 || extra.trim() !== "";

  return (
    <div className="min-h-full bg-canvas">
      <header className="sticky top-0 z-20 border-b border-line bg-canvas/80 backdrop-blur">
        <div className="mx-auto flex h-16 max-w-7xl items-center gap-6 px-5 sm:px-8">
          <span className="flex items-center gap-2.5 font-heading text-lg font-semibold text-ink">
            <span className="grid h-8 w-8 place-items-center rounded-lg bg-gradient-to-br from-[color:var(--accent)] to-fuchsia-500 text-white shadow">
              <Brain size={18} aria-hidden />
            </span>
            Second Brain
          </span>
          <Button onClick={onOpenSample} className="ml-auto h-9 border border-line px-4">
            Open sample
          </Button>
        </div>
      </header>

      <section className="relative overflow-hidden">
        <div
          aria-hidden
          className="pointer-events-none absolute -left-40 -top-40 h-[40rem] w-[40rem] rounded-full opacity-60 blur-3xl"
          style={{ background: "radial-gradient(circle, var(--accent-soft), transparent 65%)" }}
        />
        <div className="relative mx-auto grid max-w-7xl gap-12 px-5 py-12 sm:px-8 lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)] lg:py-16">
          <div className="animate-rise">
            <h1 className="text-4xl leading-[1.08] text-ink sm:text-5xl lg:text-6xl">
              Your whole life.
              <span className="block bg-gradient-to-r from-[color:var(--accent)] to-fuchsia-500 bg-clip-text text-transparent">
                One workspace.
              </span>
            </h1>
            <p className="mt-4 max-w-lg text-lg text-muted">
              Lessons, money, books, workouts, family: stop splitting your life across apps. Pick
              what you juggle and Second Brain builds one connected workspace around you.
            </p>

            <form
              onSubmit={(event: FormEvent) => {
                event.preventDefault();
                void build(areas, "", extra);
              }}
              className="mt-8"
            >
              <p className="text-sm font-medium text-ink">What's part of your life right now?</p>
              <div role="group" aria-label="Parts of your life" className="mt-3 flex flex-wrap gap-2">
                {AREAS.map((area) => {
                  const on = areas.includes(area.key);
                  return (
                    <button
                      key={area.key}
                      type="button"
                      role="checkbox"
                      aria-checked={on}
                      onClick={() => toggle(area.key)}
                      className={clsx(
                        "flex items-center gap-2 rounded-full border-2 py-1.5 pl-1.5 pr-3.5 text-sm font-medium transition-all",
                        on ? "border-transparent text-white shadow-md" : "border-line bg-surface text-ink hover:-translate-y-0.5",
                      )}
                      style={on ? { background: area.color } : undefined}
                    >
                      <span
                        className="grid h-7 w-7 place-items-center rounded-full"
                        style={{ background: on ? "rgb(255 255 255 / 0.22)" : `color-mix(in oklab, ${area.color} 18%, transparent)`, color: on ? "white" : area.color }}
                      >
                        {on ? <Check size={15} strokeWidth={3} /> : <Icon name={area.icon} size={15} />}
                      </span>
                      {area.label}
                    </button>
                  );
                })}
              </div>

              <div className="mt-5 flex items-center gap-2 rounded-xl border border-line bg-surface p-1.5 pl-4 shadow-xl focus-within:border-[color:var(--accent)]">
                <input
                  value={extra}
                  onChange={(event) => setExtra(event.target.value)}
                  aria-label="Anything else, in your own words"
                  placeholder="Anything else? e.g. I'm a nursing student and I get paid weekly"
                  className="h-11 min-w-0 flex-1 bg-transparent text-base text-ink outline-none placeholder:text-muted"
                />
                <Button type="submit" variant="primary" disabled={!ready} className="h-11 px-5 font-medium">
                  <WandSparkles size={17} /> Build{areas.length > 1 ? ` (${areas.length} areas)` : ""}
                </Button>
              </div>
            </form>
            {error && <p role="alert" className="mt-3 text-sm text-danger">{error}</p>}

            <div className="mt-6">
              <p className="text-xs font-medium uppercase tracking-wider text-muted">Or start from</p>
              <div className="mt-2 flex flex-wrap gap-2">
                {PRESETS.map((preset) => (
                  <button
                    key={preset.name}
                    type="button"
                    onClick={() => void build(preset.areas, preset.who, "")}
                    className="group flex items-center gap-2 rounded-xl border border-line bg-surface px-3 py-2 text-sm text-ink transition-all hover:-translate-y-0.5 hover:shadow-lg"
                  >
                    <span className="flex -space-x-1.5">
                      {AREAS.filter((a) => preset.areas.includes(a.key)).map((a) => (
                        <span key={a.key} className="grid h-6 w-6 place-items-center rounded-full border-2 border-[color:var(--surface)] text-white" style={{ background: a.color }}>
                          <Icon name={a.icon} size={11} />
                        </span>
                      ))}
                    </span>
                    <span className="font-medium">{preset.name}</span>
                    <ArrowRight size={14} className="text-muted transition-transform group-hover:translate-x-0.5" />
                  </button>
                ))}
              </div>
            </div>

            <ul className="mt-7 flex flex-wrap gap-x-5 gap-y-2 text-sm text-muted">
              <li className="flex items-center gap-1.5"><Check size={15} className="text-emerald-500" /> Everything connected</li>
              <li className="flex items-center gap-1.5"><Undo2 size={15} className="text-emerald-500" /> Undo anything</li>
              <li className="flex items-center gap-1.5"><WifiOff size={15} className="text-emerald-500" /> Works offline</li>
            </ul>
            <button type="button" onClick={onGuided} className="mt-5 text-sm text-muted underline-offset-4 hover:text-ink hover:underline">
              Not sure? Answer a few questions instead <ArrowRight size={13} className="inline" />
            </button>
          </div>

          <div className="relative hidden animate-rise self-start [animation-delay:120ms] lg:block">
            <div className="absolute -inset-4 rounded-[2rem] bg-gradient-to-br from-[color:var(--accent)] to-fuchsia-500 opacity-20 blur-2xl" aria-hidden />
            <div className="relative overflow-hidden rounded-2xl border border-line bg-surface shadow-2xl">
              <div className="flex items-center gap-2 border-b border-line px-4 py-2.5">
                <span className="flex gap-1.5" aria-hidden>
                  <span className="h-3 w-3 rounded-full bg-[#ff5f57]" />
                  <span className="h-3 w-3 rounded-full bg-[#febc2e]" />
                  <span className="h-3 w-3 rounded-full bg-[#28c840]" />
                </span>
                <span className="mx-auto rounded-md bg-subtle px-3 py-0.5 text-xs text-muted">
                  {live.spec.name} · {live.spec.pages.map((p) => p.title).join(" · ")}
                </span>
              </div>
              <MiniWorkspace key={showcase} result={live} scale={0.45} className="h-[30rem] animate-fade" />
            </div>
            <div className="mt-3 flex justify-center gap-1.5" aria-hidden>
              {SHOWCASE.map((_, i) => (
                <span key={i} className={`h-1.5 rounded-full transition-all ${i === showcase ? "w-6 bg-accent" : "w-1.5 bg-line"}`} />
              ))}
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}

/** The wait, as a show: each part of life appears as it's being designed. */
function BuildShow({ parts }: { parts: string[] }) {
  const [step, setStep] = useState(0);
  useEffect(() => {
    const timer = setInterval(() => setStep((s) => Math.min(s + 1, STEPS.length - 1)), 3800);
    return () => clearInterval(timer);
  }, []);

  return (
    <main className="relative grid min-h-full place-items-center overflow-hidden bg-canvas px-6" aria-busy="true">
      <div
        aria-hidden
        className="pointer-events-none absolute left-1/2 top-1/2 h-[40rem] w-[40rem] -translate-x-1/2 -translate-y-1/2 animate-pulse rounded-full opacity-60 blur-3xl"
        style={{ background: "radial-gradient(circle, var(--accent-soft), transparent 65%)" }}
      />
      <div className="relative w-full max-w-xl text-center">
        <div className="relative mx-auto h-24 w-24">
          <span className="absolute inset-0 animate-ping rounded-3xl bg-accent opacity-20" />
          <span className="relative grid h-24 w-24 place-items-center rounded-3xl bg-gradient-to-br from-[color:var(--accent)] to-fuchsia-500 text-white shadow-2xl">
            <Brain size={44} aria-hidden />
          </span>
        </div>
        <p className="mt-8 text-sm font-medium uppercase tracking-wider text-accent">Building your workspace</p>
        <div className="mt-4 flex flex-wrap justify-center gap-2">
          {parts.map((part) => (
            <span key={part} className="rounded-full border border-line bg-surface px-3 py-1 text-sm text-ink">{part}</span>
          ))}
        </div>
        <ol className="mt-10 space-y-2.5 text-left" aria-live="polite">
          {STEPS.slice(0, step + 1).map((label, index) => (
            <li key={label} className="flex animate-rise items-center gap-3 rounded-xl border border-line bg-surface px-4 py-3 text-sm text-ink shadow-sm">
              {index < step ? (
                <span className="grid h-5 w-5 place-items-center rounded-full bg-accent text-accent-fg"><Check size={12} strokeWidth={3} /></span>
              ) : (
                <span className="h-5 w-5 animate-spin rounded-full border-2 border-[color:var(--accent)] border-t-transparent" />
              )}
              {label}
            </li>
          ))}
        </ol>
      </div>
    </main>
  );
}
