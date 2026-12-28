# Second Brain

**A workspace app that shapes itself around the person using it.**

Team DiGa Labs · AI Builder Cup 2026 (reached round 2) · [Live prototype](https://project-c38d588c-62fa-4a6f-9ba.web.app)

A team of two, sharing the work equally, built with Claude Code as our coding assistant. I led the onboarding interview, the blueprints and composer, and the workspace views.

## The problem

Productivity tools are one-size-fits-all. A student, a freelancer and a retired teacher all get the same empty pages, have to set up the structure themselves, and start over whenever they change how they work.

## How it works

There are two ways to get a workspace:

1. **Answer a short interview.** You pick what's on your plate, answer a few follow-ups (only the ones your picks need), and choose a look. A live preview builds as you answer. The composer then merges the matching **blueprints** into one workspace, with a home page and starter items.
2. **Describe it.** Type what you want in plain words, and the **Architect** (Gemini) proposes a workspace spec. You can also ask it to change an existing workspace.

Either way, the result is a **spec**: configuration, never code. Every spec, whether a person or the AI wrote it, passes the same validator before it is applied. If the AI's proposal fails, the problems go back to the model for one more try, and if no model is available, building falls back to the closest blueprints, so it always works.

## What's in this repository

- **Onboarding interview** with conditional follow-up questions and a live preview
- **Six blueprints:** reader, student, fitness, kids, care and work
- **Composer** that merges the chosen blueprints into one valid workspace
- **Four looks** (Minimal, Library, Playful, Arcade) and **motivation levels**, from none to XP and challenges
- **AI Architect** on Gemini that builds or changes a workspace from a description, behind a small LLM interface so tests can use a fake model
- **Typed workspace spec** defined with Pydantic and exported as OpenAPI; the frontend's TypeScript types are generated from it, so both sides always agree
- **Five views** over the same items: table, board, calendar, list and document
- **Undoable, validated edits** and **local-first storage** (IndexedDB with an event log)
- **FastAPI backend** on Google Cloud Run and a **React frontend** on Firebase Hosting
- **Tests** with pytest and Vitest

## Run it locally

```bash
# frontend
npm install
npm run dev:web

# backend
cd backend
pip install -r requirements.txt -r requirements-dev.txt
uvicorn app.main:app --reload
pytest
```

Copy `.env.example` to `.env` and add your own values first. Without a Gemini key, the Architect falls back to the blueprints. Real keys are never committed.

## Stack

React 18, TypeScript, Vite, Tailwind CSS, Zustand, TanStack Query, dnd-kit, Zod · Python, FastAPI, Pydantic · Gemini · Firebase Hosting, Google Cloud Run · pytest, Vitest


