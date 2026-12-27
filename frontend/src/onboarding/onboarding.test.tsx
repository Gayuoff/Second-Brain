// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeAll, beforeEach, describe, expect, it, vi } from "vitest";
import { Root } from "@/Root";
import buildExample from "../../../shared/fixtures/build_example.json";
import interview from "../../../shared/fixtures/interview.json";

// The backend's real interview and a real build result (exported by scripts/export_schema.py).
function mockBackend({ offline = false } = {}) {
  const fetchMock = vi.fn(async (url: string, init?: RequestInit) => {
    if (offline) throw new TypeError("Failed to fetch");
    const body = url.endsWith("/interview") ? interview : buildExample;
    void init;
    return new Response(JSON.stringify(body), { status: 200 });
  });
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

beforeAll(() => {
  Element.prototype.scrollIntoView = () => {};
  Object.defineProperty(window, "matchMedia", {
    value: (media: string) => ({
      matches: media.includes("min-width"),
      media,
      addEventListener: () => {},
      removeEventListener: () => {},
    }),
  });
  globalThis.ResizeObserver = class {
    observe() {}
    unobserve() {}
    disconnect() {}
  };
});

beforeEach(() => localStorage.clear());
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  window.history.replaceState(null, "", "/");
});

const choose = (name: RegExp) => fireEvent.click(screen.getByRole("checkbox", { name }));
const pick = (name: RegExp) => fireEvent.click(screen.getByRole("radio", { name }));
const proceed = () => fireEvent.click(screen.getByRole("button", { name: /Continue/ }));
const heading = (text: string) => screen.findByRole("heading", { level: 1, name: text });

describe("first-run experience", () => {
  it("walks through the interview and opens the built workspace", async () => {
    const fetchMock = mockBackend();
    render(<Root />);
    fireEvent.click(await screen.findByRole("button", { name: /Answer a few questions instead/ }));

    fireEvent.click(await screen.findByRole("button", { name: /Let's start/ }));
    await heading("What's on your plate right now?");
    const continueButton = screen.getByRole("button", { name: /Continue/ }) as HTMLButtonElement;
    expect(continueButton.disabled).toBe(true);
    choose(/Reading/);
    choose(/Studying/);
    proceed();

    // Follow-ups appear only for what was chosen; single choices move on by themselves.
    await heading("While you read, you…");
    choose(/Highlight lines I love/);
    proceed();
    await heading("How much do you want to read this year?");
    pick(/A book a month/);
    await heading("When are your next exams?");
    pick(/In the next 2 weeks/);
    await heading("You like to study with…");
    choose(/Flashcards/);
    proceed();

    await heading("Pick a look");
    // Each look shows the person's own workspace, built live by the backend.
    await waitFor(() =>
      expect(fetchMock.mock.calls.some(([url]) => String(url).endsWith("/build"))).toBe(true),
    );
    pick(/Library/);
    await heading("What keeps you going?");
    pick(/Full game mode/);
    await heading("Name your space");
    fireEvent.change(screen.getByRole("textbox"), { target: { value: "Maya's brain" } });
    fireEvent.click(screen.getByRole("button", { name: /Build my space/ }));

    // The workspace opens, built from the answers.
    expect((await screen.findAllByText("Maya's brain")).length).toBeGreaterThan(0);
    expect(await screen.findByRole("link", { name: "Library" })).toBeTruthy();

    const lastBuild = fetchMock.mock.calls.filter(([url]) => String(url).endsWith("/build")).at(-1)!;
    const sent = JSON.parse(String(lastBuild[1]?.body)) as { answers: Record<string, unknown> };
    expect(sent.answers).toMatchObject({
      focus: ["reader", "student"],
      reader_habits: ["highlight"],
      student_exams: "soon",
      style: "library",
      motivation: "gamified",
      name: "Maya's brain",
    });
    expect(localStorage.getItem("sb:current-workspace")).toBeTruthy();
  });

  it("can go back, and keeps earlier answers", async () => {
    mockBackend();
    render(<Root />);
    fireEvent.click(await screen.findByRole("button", { name: /Answer a few questions instead/ }));
    fireEvent.click(await screen.findByRole("button", { name: /Let's start/ }));
    await heading("What's on your plate right now?");
    choose(/Fitness/);
    proceed();
    await heading("What's your goal?");
    fireEvent.click(screen.getByRole("button", { name: /Back/ }));
    await heading("What's on your plate right now?");
    expect(screen.getByRole("checkbox", { name: /Fitness/ }).getAttribute("aria-checked")).toBe("true");
  });

  it("offers retry and the sample workspace when the backend is unreachable", async () => {
    mockBackend({ offline: true });
    render(<Root />);
    fireEvent.click(await screen.findByRole("button", { name: /Answer a few questions instead/ }));
    const alert = await screen.findByRole("alert");
    expect(alert.textContent).toMatch(/Can't reach the Second Brain server/);
    fireEvent.click(within(alert).getByRole("button", { name: /Explore a sample workspace/ }));
    expect((await screen.findAllByText("Study HQ")).length).toBeGreaterThan(0);
  });
});
