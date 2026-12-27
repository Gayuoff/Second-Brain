import type { Answers } from "@/api/onboarding";
import type { Question } from "@/domain";

/** The questions to ask, given the answers so far: follow-ups only for what was chosen. */
export function visibleQuestions(questions: Question[], answers: Answers): Question[] {
  return questions.filter((q) => {
    if (!q.showIf) return true;
    const answer = answers[q.showIf.question];
    return Array.isArray(answer) ? answer.includes(q.showIf.includes) : answer === q.showIf.includes;
  });
}

export function isAnswered(question: Question, answer: Answers[string] | undefined): boolean {
  if (!question.required) return true;
  if (Array.isArray(answer)) return answer.length > 0;
  return typeof answer === "string" && answer.trim() !== "";
}

/** Answers for questions that are no longer asked are dropped, so they can't shape the build. */
export function pruneAnswers(questions: Question[], answers: Answers): Answers {
  const asked = new Set(visibleQuestions(questions, answers).map((q) => q.key));
  return Object.fromEntries(Object.entries(answers).filter(([key]) => asked.has(key)));
}
