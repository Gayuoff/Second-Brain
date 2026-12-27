# Second Brain

**A workspace app that shapes itself around the person using it.**

Team DiGa Labs · AI Builder Cup 2026 (reached round 2) · [Live prototype](https://project-c38d588c-62fa-4a6f-9ba.web.app)

My part: I co-developed the idea and the prototype with my teammate. Built with AI coding assistants.

## The problem

Productivity tools are one-size-fits-all. A student, a freelancer and a retired teacher all get the same empty pages, have to set up the structure themselves, and start over whenever they change how they work.

## The idea

You answer a short interview about your life and how you like to work, and the app assembles a workspace for you from ready-made blocks such as a reading shelf, a planner or a client board. You can switch methods, looks or views later without losing data.

## What this repository contains

This is the **workspace core**: the engine that the interview and the AI will build on.

- **A typed workspace spec.** One workspace (its item types, fields, pages and views) is described as data, not code. The spec is defined with Pydantic in the backend and exported as OpenAPI, and the frontend's TypeScript types are generated from it, so both sides always agree. A spec that passes validation can always be rendered.
- **Five views over the same items:** table, board, calendar, list and document.
- **Safe editing.** Every structural change is a validated edit to the spec and can be undone.
- **Local-first storage.** Items, relations and the spec are saved in the browser (IndexedDB) as an event log, so the workspace survives a reload and changes wait in an outbox until the server confirms them.
- **Keyboard-friendly UI** with a command palette and shortcuts.
- **A FastAPI backend** with the domain models and a health endpoint, deployed on Cloud Run; the frontend is on Firebase Hosting.
- **Tests** with pytest (backend) and Vitest (frontend).

## Not built yet

The 60-second interview, the blueprint library and the Gemini-powered steps (turning the interview into a spec, and reading a photo or PDF of a syllabus into calendar deadlines) are designed but not in this repository. The [pitch deck](docs/Second-Brain-deck.pdf) shows the full plan.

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

Copy `.env.example` to `.env` and fill in your own values first. Real keys are never committed.

## Stack

React 18, TypeScript, Vite, Tailwind CSS, Zustand, TanStack Query, dnd-kit, Zod · Python, FastAPI, Pydantic · Firebase Hosting, Google Cloud Run · pytest, Vitest
