import { describe, expect, it } from "vitest";
import type { Interview } from "@/domain";
import interviewJson from "../../../shared/fixtures/interview.json";
import { isAnswered, pruneAnswers, visibleQuestions } from "./flow";

const { questions } = interviewJson as unknown as Interview;
const keys = (answers: Record<string, string | string[]>) =>
  visibleQuestions(questions, answers).map((q) => q.key);

describe("interview flow", () => {
  it("asks only the common questions before anything is chosen", () => {
    expect(keys({})).toEqual(["focus", "style", "motivation", "name"]);
  });

  it("adds follow-ups only for what was chosen", () => {
    const asked = keys({ focus: ["reader", "fitness"] });
    expect(asked).toContain("reader_habits");
    expect(asked).toContain("fitness_goal");
    expect(asked.some((k) => k.startsWith("student_"))).toBe(false);
  });

  it("drops answers to questions no longer asked", () => {
    const pruned = pruneAnswers(questions, {
      focus: ["reader"],
      reader_habits: ["highlight"],
      student_exams: "soon",
    });
    expect(pruned).toEqual({ focus: ["reader"], reader_habits: ["highlight"] });
  });

  it("knows when a question is answered; the name is optional", () => {
    const byKey = Object.fromEntries(questions.map((q) => [q.key, q]));
    expect(isAnswered(byKey.focus!, [])).toBe(false);
    expect(isAnswered(byKey.focus!, ["reader"])).toBe(true);
    expect(isAnswered(byKey.motivation!, undefined)).toBe(false);
    expect(isAnswered(byKey.name!, undefined)).toBe(true);
  });
});
