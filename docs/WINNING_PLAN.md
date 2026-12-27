# Second Brain: what it takes to win

*Status as of 18 Oct 2026, after commit `4f7661f`.*

---

## 1. The ambition, in one line

> **Every other tool makes you work its way. Second Brain builds itself around the way you work, for any person, any method and any scale, and turns what you capture into what you do.**

Everything we build should prove one of three claims:

1. **It adapts to the person.** It asks a few questions, then builds experiences shaped around their life: a bookshelf and Kindle-style reader for a reader, a run log for a runner, a large-text medicine checklist for a 75-year-old. Every person gets a different app from the same engine. *(How: [SCENARIOS.md](SCENARIOS.md).)*
2. **Nothing is ever lost.** Captured knowledge doesn't sit unused. It comes back at the right moment as action.
3. **It scales from one person to an organisation.** The same data, with each person seeing it their own way, under company rules.

If a feature doesn't prove one of these, it doesn't belong in the competition build.

---

## 2. Where we are: an honest score

### POC completeness: **about 25%**

Weighted by what judges will see and score:

| Area | Weight | Done | Score | What exists | What's missing |
|---|---:|---:|---:|---|---|
| **Describe it, and it gets built** (the core pitch) | 25 | 0% | 0 | Spec format designed for it; validation in place | Prompt flow, planner, preview, Gemini |
| **Workspace engine** | 20 | 85% | 17 | Validated specs, local-first store, undo for everything, offline, 5 renderers, layout editing | Types & fields editor, view settings, item detail panel |
| **Adapts personality** (pro, playful, gamified) | 10 | 30% | 3 | 4 tones × light/dark in design tokens | UI to switch tone, rules engine (XP, streaks), journeys |
| **Capture & knowledge loop** | 15 | 0% | 0 | Event log ready to feed it | Voice, photo/PDF, ink, resurfacing |
| **Cloud backend** (Google Cloud) | 10 | 10% | 1 | FastAPI skeleton, shared domain models | Auth, sync, API, deployment |
| **Scale story** (teams, enterprise) | 5 | 0% | 0 | Designed (policy layers, "view as") | Any working slice |
| **Demo & pitch** | 10 | 10% | 1 | Runs locally with starter data | Landing page, script, video, deck |
| **Quality evidence** | 5 | 70% | 3.5 | 171 tests, 101 KB bundle, keyboard support | Lighthouse and accessibility audit, real-user feedback |
| **Total** | **100** | | **≈ 25** | | |

### Does it win today? **No.**

What we have is **an excellent foundation that judges can't see yet.** The hardest invisible engineering is done well:
- validated specs, with the frontend and backend checked against the same test cases;
- event-sourced data, so every action can be undone;
- offline-first storage;
- a small bundle.

That's the kind of foundation winning teams usually *don't* have. But in a 3–5 minute demo, today's build looks like **a well-made Notion-lite**. The moment that makes people lean forward ("I described myself and my workspace built itself") doesn't exist yet.

**The good news:** because the foundation is solid, each "wow" moment is now a contained piece of work, not a rewrite.

---

## 3. What winning a big competition actually requires

Big competitions (national and international hackathons, startup challenges, Google Cloud events) are judged roughly like this:

| Criterion | Typical weight | What wins it | Where we stand |
|---|---|---|---|
| **Innovation / originality** | 25–30% | A new idea judges haven't seen, shown, not just told | Strong idea, **not shown yet** |
| **Technical execution** | 20–25% | Works live, handles failure, visibly sophisticated | **Strong** underneath, needs to be visible |
| **Impact / usefulness** | 20% | Real people, real problem, evidence | Problem is clear; **no user evidence yet** |
| **Design / UX** | 15% | Feels finished and premium, not like a prototype | Good base; **needs onboarding and polish** |
| **Presentation** | 10–15% | Tight story, rehearsed, backup video | **Not started** |
| **Sponsor tech** (e.g. Google Cloud) | bonus | Meaningful use, not a logo | Planned; **not deployed yet** |

**Winning projects share five traits:**
1. **One sentence everyone remembers.** Ours: *"The workspace that builds itself around you."*
2. **Three unforgettable moments** in the demo, not ten features.
3. **It works live**, with a fallback for every risky step. Nothing dies on stage.
4. **Evidence:** real users, numbers and a deployed URL judges can open.
5. **A credible "what's next"**: the enterprise and scale story, with business sense.

---

## 4. The bar: what "competition-ready" means for us

Measurable targets. If we hit these, we're in contention at any level.

### Product bar
- [ ] **First-run interview in under 90 seconds**, with the workspace **visibly building itself** beside the questions
- [ ] **Live style previews** of the person's own workspace before they commit (Minimal, Library, Playful, Arcade)
- [ ] **4 hero scenarios built deep** (Reader, Student, Kids' quests, Senior care) and **20+ blueprints** working in a gallery
- [ ] **Reader moment**: open a book, highlight a line, add a thought → it appears on the quote wall and as tomorrow's daily quote
- [ ] **Switch method live** (PARA → GTD → Kanban) over the same items, with **zero data lost**
- [ ] **A capture-to-structure moment**: photo or PDF of a timetable or syllabus → every deadline lands on the calendar
- [ ] **Gamification switch**: XP and streaks appear when the user asks for "make it fun", over the same data
- [ ] **"View as"**: the same workspace seen as a 12-year-old, a professional and a manager
- [ ] **Undo anything, offline, survives reload** *(already done)*

### Engineering bar
- [ ] Deployed on **Cloud Run**, with a public URL that works on judges' phones
- [ ] **Google sign-in**, data synced across two devices live on stage
- [ ] **Gemini on Vertex AI**, with an **offline planner fallback** so the demo can't fail
- [ ] Interactions under 50 ms; main bundle under 150 KB compressed *(now 101 KB)*
- [ ] Lighthouse ≥ 95 for performance and accessibility; full keyboard use
- [ ] Every AI output validated before it's applied *(validator already built and parity-tested)*

### Evidence bar
- [ ] **8–10 real users** across ages (student, parent, professional, older adult) try it. Collect quotes and 1–2 measurable results (e.g. "set up in 40 seconds vs 25 minutes in Notion")
- [ ] One-page architecture diagram, test count, performance numbers
- [ ] 2-minute **backup demo video**, recorded in case the venue's Wi-Fi or AI fails

---

## 5. The demo we're building toward (3 minutes)

| Time | Moment | What judges see | Claim it proves |
|---|---|---|---|
| 0:00 | **The problem** | One slide: Notion + Todoist + Drive + GoodNotes, all half-used | Tools force their way on you |
| 0:20 | **The interview** | Tap 5 answers: *Studying + Reading*, exams soon, highlights a lot. **The workspace builds itself beside the questions** | Adapts to the person |
| 0:50 | **Pick a look** | Their own workspace in Minimal, Library, Playful, Arcade, live. Tap Library | Any personality |
| 1:05 | **The reader** | Open a book on the shelf, highlight a line, add a thought → it lands on the quote wall, linked to the book and page | Nothing is lost |
| 1:35 | **"Make it fun"** | Switch motivation to game mode: XP, streaks, the exam becomes a boss battle. Same data | Any personality |
| 1:55 | **Another life** | Restart as a 75-year-old caring for health: large text, medicine checklist, family contacts, in 30 seconds | Any person, any age |
| 2:20 | **View as** | A parent's view of a child's homework quests, over the same data | Scales to families and teams |
| 2:40 | **Close** | Deployed URL and QR code, numbers, user quotes, the one-liner | Real, works, and wanted |

**Every moment needs a fallback**: the offline planner instead of Gemini, a pre-captured syllabus result, a local build if the network drops.

---

## 6. The plan: from 25% to winning

The team has decided **AI comes after the non-AI foundation is complete.** This plan respects that. One adjustment keeps the AI risk low: **build the prompt → preview → build flow now, using the rule-based offline planner** (no AI). The demo flow then exists early, and Gemini plugs in later as a replacement planner with no UI changes.

### Phase A: the adaptive workspace (no AI)
Details and the block priorities are in [SCENARIOS.md](SCENARIOS.md).

| Batch | Delivers | Demo moment it enables |
|---|---|---|
| **2B Blueprint engine** (backend) | Interview questions, 6 hero blueprints, a composer that merges them into one valid workspace, style + motivation in the spec | It builds itself |
| **2C First-run experience** (frontend) | Welcome → question cards with the live-building preview → style previews → motivation → reveal; 4 style packs | The interview, pick a look |
| 2D Blocks | Logger, Shelf, Quote wall, Progress, Dashboard | Hero scenarios |
| 2E Rules & game layer | XP, streaks, quests, boss battles; journeys | "Make it fun" |
| 2F Reader + Annotate | EPUB/PDF reader, highlights → quotes → daily quote | The reader |
| 2G Personal-app tools | Types & fields editor, view settings, item detail panel | Build anything by hand |
| 2H Capture | Quick capture, voice dictation, stylus ink | Captures anything |

### Phase B: cloud (Google Cloud)
| Batch | Delivers |
|---|---|
| B1 Accounts | Google sign-in (Firebase Auth) |
| B2 Backend API | FastAPI: workspaces, validation, token checks; tests against emulator |
| B3 Sync | Outbox → Firestore, live updates on a second device, offline catch-up |
| B4 Security & deploy | Firestore rules, Docker, Cloud Run, public URL, automatic tests on every push |

### Phase C: AI (the multiplier)
| Batch | Delivers |
|---|---|
| C1 Gemini Architect | Replaces the offline planner; validated structured output; one repair retry |
| C2 Multimodal capture | Photo/PDF/voice → items and deadlines |
| C3 Knowledge loop | Embeddings, linking, resurfacing ("you saved this idea 2 weeks ago…") |
| C4 Agents | Daily brief, inbox triage |

### Phase D: win the room
| Batch | Delivers |
|---|---|
| D1 Onboarding & polish | First-run experience, empty states, motion, sound-free delight |
| D2 User evidence | 8–10 testers, quotes, one measured result |
| D3 Pitch | Deck, script, rehearsals ×5, backup video, QR code to the live app |

### Time split (set the dates once the competition deadline is known)
**Phases A and B must not take more than 55% of the remaining time.** Phase C carries the most visible value, and Phase D decides close contests. If time runs short, cut from Phase A (2G, 2H), never from 2B, 2C, C1 or D.

---

## 7. Answers we must have ready

| Judges will ask | Our answer |
|---|---|
| *"Isn't this just Notion AI?"* | Notion AI writes content inside Notion's fixed structure. We generate **the structure, the behaviour and the personality**, and the result works offline, under any method, for any age. |
| *"What if the AI generates something broken?"* | It can't reach the screen. Every AI output is a spec that must pass the same validator as human edits, and that validator is tested identically on frontend and backend. |
| *"Privacy?"* | Local-first: data lives on the device and syncs only to the user's account. The AI never runs code, only proposes configuration that the user previews and can undo. |
| *"Who pays?"* | Free for individuals. Teams pay per seat. Enterprises pay for policy layers, SSO and audit, all built on the same engine. |
| *"Why will people switch?"* | Setup drops from hours to seconds, and they never have to choose one method or one app again. |

---

## 8. What NOT to build before the competition

These are good ideas, but they don't move the score: template marketplace, native mobile apps, multi-region, AlloyDB migration, microservices, plugin SDK, real-time multiplayer cursors. **Mention them on the "what's next" slide; don't build them.**

---

## 9. Where the foundation stands (for reference)

| Proof point | Status |
|---|---|
| Commits | `d6c0a02` foundation (1a–1d), `4f7661f` editing layer (1e) |
| Tests | 123 frontend + 48 backend = **171 passing** |
| Validator parity | 35 shared cases; frontend and backend must agree on every one |
| Main bundle | **101 KB** compressed (budget 200 KB) |
| Renderers | Board, list, table, calendar, doc (each loads on demand) |
| Data safety | Event-sourced, undo for every action, offline, survives reload |
| Not yet verified by hand | Drag and resize in the browser (no automated layout tests possible) |

---

## 10. The bottom line

- **Foundation quality:** competition-winning level already.
- **Visible product:** about a quarter of the way there.
- **Verdict:** *Not a winner yet, but a strong position to become one*. The hard, invisible engineering is done; what's left is the visible magic, real-user evidence and a rehearsed story.
- **The single most important next decision:** fix the competition **deadline**, then lock the time split in section 6 so the AI and the pitch get the time they need.
