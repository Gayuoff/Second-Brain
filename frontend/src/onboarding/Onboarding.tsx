import { clsx } from "clsx";
import { ArrowLeft, ArrowRight, Brain, Sparkles } from "lucide-react";
import { type KeyboardEvent, useEffect, useMemo, useRef, useState } from "react";
import { type Answers, buildWorkspace, fetchInterview } from "@/api/onboarding";
import type { BuildResult, Interview, Theme } from "@/domain";
import { Button } from "@/design/Button";
import { useApplyTheme, useColorMode } from "@/design/colorMode";
import { Icon } from "@/design/Icon";
import { errorMessage } from "@/design/toast";
import { ChoiceGrid } from "./ChoiceGrid";
import { isAnswered, pruneAnswers, visibleQuestions } from "./flow";
import { MiniWorkspace } from "./MiniWorkspace";
import { StylePicker } from "./StylePicker";
import { useLivePreview } from "./useLivePreview";

export const ONBOARDING_THEME: Theme = {
  accent: "#6366f1",
  style: "minimal",
  motivation: "none",
  density: "comfortable",
  radius: "md",
  mode: "system",
};

/** Single choices move on by themselves after this pause, so the tap is seen to register. */
const AUTO_ADVANCE_MS = 260;

interface OnboardingProps {
  onComplete: (result: BuildResult) => Promise<void> | void;
  onOpenSample: () => void;
}

/**
 * The first-run experience: a few questions with the workspace building itself beside them,
 * a look picked from live previews, then the finished workspace.
 */
export function Onboarding({ onComplete, onOpenSample }: OnboardingProps) {
  const { dark } = useColorMode("system");
  useApplyTheme(ONBOARDING_THEME, dark);

  const [attempt, setAttempt] = useState(0);
  const [interview, setInterview] = useState<Interview | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  useEffect(() => {
    const controller = new AbortController();
    setLoadError(null);
    fetchInterview(controller.signal)
      .then(setInterview)
      .catch((error: unknown) => {
        if (!controller.signal.aborted) setLoadError(errorMessage(error));
      });
    return () => controller.abort();
  }, [attempt]);

  const [started, setStarted] = useState(false);
  const [step, setStep] = useState(0);
  const [answers, setAnswers] = useState<Answers>({});
  const [building, setBuilding] = useState(false);
  const [buildError, setBuildError] = useState<string | null>(null);
  const advance = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  const heading = useRef<HTMLHeadingElement>(null);

  const questions = useMemo(
    () => (interview ? visibleQuestions(interview.questions, answers) : []),
    [interview, answers],
  );
  const pruned = useMemo(
    () => (interview ? pruneAnswers(interview.questions, answers) : answers),
    [interview, answers],
  );
  const hasFocus = Array.isArray(answers.focus) && answers.focus.length > 0;
  const preview = useLivePreview(pruned, started && hasFocus);

  // Move focus to each new question, so keyboard and screen-reader users follow along.
  useEffect(() => {
    if (started) heading.current?.focus();
  }, [started, step]);
  useEffect(() => () => clearTimeout(advance.current), []);

  if (!started) {
    return (
      <Welcome
        ready={interview !== null}
        error={loadError}
        onStart={() => setStarted(true)}
        onRetry={() => setAttempt((n) => n + 1)}
        onOpenSample={onOpenSample}
      />
    );
  }
  if (building) return <Building result={preview.result} />;

  const question = questions[Math.min(step, questions.length - 1)];
  if (!question) return null;
  const answer = answers[question.key];
  const ready = isAnswered(question, answer);
  const last = step >= questions.length - 1;
  const headingId = `question-${question.key}`;

  async function finish() {
    setBuilding(true);
    setBuildError(null);
    try {
      await onComplete(await buildWorkspace(pruned));
    } catch (error) {
      setBuildError(errorMessage(error));
      setBuilding(false);
    }
  }

  function next() {
    clearTimeout(advance.current);
    if (!ready) return;
    if (last) void finish();
    else setStep((s) => s + 1);
  }

  function back() {
    clearTimeout(advance.current);
    if (step === 0) setStarted(false);
    else setStep((s) => s - 1);
  }

  function answerWith(value: string | string[], autoAdvance: boolean) {
    setAnswers((current) => ({ ...current, [question!.key]: value }));
    clearTimeout(advance.current);
    if (autoAdvance && !last) {
      advance.current = setTimeout(() => setStep((s) => s + 1), AUTO_ADVANCE_MS);
    }
  }

  function onKeyDown(event: KeyboardEvent) {
    const target = event.target as HTMLElement;
    if (event.key === "Enter" && target.tagName !== "BUTTON" && target.tagName !== "TEXTAREA") {
      event.preventDefault();
      next();
    }
  }

  const wide = question.kind === "style";

  return (
    <div className="flex min-h-full flex-col bg-canvas" onKeyDown={onKeyDown}>
      <div
        className="fixed inset-x-0 top-0 z-10 h-1 bg-subtle"
        role="progressbar"
        aria-label="Interview progress"
        aria-valuemin={0}
        aria-valuemax={questions.length}
        aria-valuenow={step + 1}
      >
        <div
          className="h-full bg-accent transition-[width] duration-500"
          style={{ width: `${((step + 1) / questions.length) * 100}%` }}
        />
      </div>

      <div
        className={clsx(
          "mx-auto grid w-full max-w-7xl flex-1 gap-10 px-5 py-10 sm:px-8 lg:py-14",
          !wide && "lg:grid-cols-[minmax(0,1fr)_minmax(0,1.15fr)]",
        )}
      >
        <section key={question.key} className="flex animate-rise flex-col">
          <p className="text-sm font-medium text-accent">
            Step {step + 1} of {questions.length}
          </p>
          <h1
            id={headingId}
            ref={heading}
            tabIndex={-1}
            className="mt-2 text-3xl leading-tight text-ink outline-none sm:text-4xl"
          >
            {question.prompt}
          </h1>
          {question.help && <p className="mt-2 text-muted">{question.help}</p>}

          <div className="mt-8">
            {question.kind === "text" ? (
              <input
                autoFocus
                aria-labelledby={headingId}
                value={typeof answer === "string" ? answer : ""}
                onChange={(event) => answerWith(event.target.value, false)}
                placeholder={preview.result?.spec.name ?? "My second brain"}
                maxLength={120}
                className="w-full rounded-lg border-2 border-line bg-surface px-4 py-3 text-lg text-ink outline-none transition-colors placeholder:text-muted focus:border-[color:var(--accent)]"
              />
            ) : question.kind === "style" ? (
              <StylePicker
                choices={question.choices}
                value={typeof answer === "string" ? answer : undefined}
                result={preview.result}
                onChange={(style) => answerWith(style, true)}
                labelledBy={headingId}
              />
            ) : (
              <ChoiceGrid
                choices={question.choices}
                multi={question.kind === "multi"}
                value={answer}
                onChange={(value) => answerWith(value, question.kind !== "multi")}
                labelledBy={headingId}
              />
            )}
          </div>

          {buildError && (
            <p role="alert" className="mt-6 rounded-lg bg-[color:color-mix(in_oklab,var(--danger)_12%,transparent)] px-4 py-3 text-sm text-danger">
              {buildError}
            </p>
          )}

          <div className="mt-10 flex items-center gap-3">
            <Button onClick={back} className="h-11 px-4">
              <ArrowLeft size={16} /> Back
            </Button>
            <Button
              variant="primary"
              onClick={next}
              disabled={!ready}
              className="ml-auto h-11 px-6 text-base font-medium"
            >
              {last ? (
                <>
                  <Sparkles size={17} /> Build my space
                </>
              ) : (
                <>
                  Continue <ArrowRight size={17} />
                </>
              )}
            </Button>
          </div>
        </section>

        {!wide && (
          <aside className="hidden lg:block" aria-label="Live preview of your workspace">
            <PreviewPanel result={preview.result} pending={preview.pending} />
          </aside>
        )}
      </div>
    </div>
  );
}

function PreviewPanel({ result, pending }: { result: BuildResult | null; pending: boolean }) {
  // Remount on each new result so the preview fades in as it changes.
  const version = result
    ? `${result.spec.views.map((v) => v.key).join()}|${result.spec.theme.style}|${result.items.length}`
    : "empty";
  return (
    <div className="sticky top-10 overflow-hidden rounded-xl border border-line bg-surface shadow-xl">
      <div className="flex items-center gap-2 border-b border-line px-4 py-2.5 text-sm">
        <span className="flex gap-1.5" aria-hidden>
          <span className="h-2.5 w-2.5 rounded-full bg-[#ff5f57]" />
          <span className="h-2.5 w-2.5 rounded-full bg-[#febc2e]" />
          <span className="h-2.5 w-2.5 rounded-full bg-[#28c840]" />
        </span>
        <span className="ml-2 font-medium text-muted">Your space</span>
        <span
          className={clsx(
            "ml-auto flex items-center gap-1.5 text-xs text-accent transition-opacity",
            pending ? "opacity-100" : "opacity-0",
          )}
        >
          <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-accent" /> Building…
        </span>
      </div>
      {result ? (
        <MiniWorkspace key={version} result={result} scale={0.46} className="h-[34rem] animate-fade" />
      ) : (
        <div className="grid h-[34rem] place-items-center p-10 text-center">
          <div className="max-w-xs space-y-3">
            <span className="mx-auto grid h-14 w-14 place-items-center rounded-2xl bg-accent-soft text-accent">
              <Sparkles size={26} aria-hidden />
            </span>
            <p className="font-medium text-ink">Your workspace appears here</p>
            <p className="text-sm text-muted">Pick what's on your plate and watch it build itself.</p>
          </div>
        </div>
      )}
    </div>
  );
}

interface WelcomeProps {
  ready: boolean;
  error: string | null;
  onStart: () => void;
  onRetry: () => void;
  onOpenSample: () => void;
}

function Welcome({ ready, error, onStart, onRetry, onOpenSample }: WelcomeProps) {
  return (
    <main className="relative grid min-h-full place-items-center overflow-hidden bg-canvas px-6 py-16">
      <div
        aria-hidden
        className="pointer-events-none absolute -top-40 left-1/2 h-[36rem] w-[36rem] -translate-x-1/2 rounded-full opacity-60 blur-3xl"
        style={{ background: "radial-gradient(circle, var(--accent-soft), transparent 70%)" }}
      />
      <div className="relative max-w-xl animate-rise text-center">
        <span className="mx-auto grid h-16 w-16 place-items-center rounded-2xl bg-accent text-accent-fg shadow-lg">
          <Brain size={32} aria-hidden />
        </span>
        <h1 className="mt-8 text-4xl leading-tight text-ink sm:text-5xl">
          Let's build your second brain
        </h1>
        <p className="mx-auto mt-4 max-w-md text-lg text-muted">
          Answer a few questions and watch a workspace build itself around the way you live, study
          and work.
        </p>

        {error ? (
          <div role="alert" className="mx-auto mt-8 max-w-md rounded-lg border border-line bg-surface p-4 text-sm">
            <p className="text-ink">{error}</p>
            <div className="mt-3 flex justify-center gap-2">
              <Button variant="primary" onClick={onRetry}>
                Try again
              </Button>
              <Button onClick={onOpenSample}>Explore a sample workspace</Button>
            </div>
          </div>
        ) : (
          <div className="mt-10 flex flex-col items-center gap-4">
            <Button
              variant="primary"
              disabled={!ready}
              onClick={onStart}
              className="h-12 px-8 text-base font-medium shadow-lg"
            >
              {ready ? "Let's start" : "Getting ready…"} <ArrowRight size={18} />
            </Button>
            <button
              type="button"
              onClick={onOpenSample}
              className="text-sm text-muted underline-offset-4 hover:text-ink hover:underline"
            >
              Or explore a sample workspace
            </button>
          </div>
        )}

        <ul className="mt-12 flex flex-wrap justify-center gap-2 text-xs text-muted">
          {["About a minute", "Works offline", "Change anything later"].map((point) => (
            <li key={point} className="rounded-full border border-line bg-surface px-3 py-1">
              {point}
            </li>
          ))}
        </ul>
      </div>
    </main>
  );
}

function Building({ result }: { result: BuildResult | null }) {
  const pages = result?.spec.pages ?? [];
  return (
    <main className="grid min-h-full place-items-center bg-canvas px-6" aria-busy="true">
      <div className="text-center">
        <span className="mx-auto grid h-16 w-16 animate-pulse place-items-center rounded-2xl bg-accent text-accent-fg shadow-lg">
          <Brain size={32} aria-hidden />
        </span>
        <h1 className="mt-6 text-2xl text-ink">Building your space…</h1>
        <ul className="mt-6 space-y-2 text-sm text-muted">
          {pages.map((page, index) => (
            <li
              key={page.key}
              className="flex animate-rise items-center justify-center gap-2"
              style={{ animationDelay: `${index * 120}ms` }}
            >
              <Icon name={page.icon} size={15} /> {page.title}
            </li>
          ))}
        </ul>
      </div>
    </main>
  );
}
