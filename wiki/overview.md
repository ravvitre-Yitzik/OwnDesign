# Overview

Source: `Interior_Design_AI_PRD_EN.md`, `README.md`.

A multi-tenant web platform where an interior design studio invites clients, and the client and
designer work on the same floor plan. AI assistance is arriving in phases: so far the consultant (saved chat) and the advisor (streaming).

## Built: Phase 1

- A designer signs up and opens a studio. One studio per owner.
- A client enters through a personal invite link that the studio emails to them; only that confirmed address can accept it, and only invited clients can start a project. The studio link shows the studio, and a guest can sketch before signing in. The client portal
  (`entry.html`) offers guest or account access, and the wizard or a blank canvas as a starting point.
- A guided wizard builds the apartment from rooms and dimensions.
- A 2D editor (SVG): walls, partitions, doors, windows, generic furniture, undo/redo, pan/zoom, keyboard use.
- Every save adds an immutable version tagged `client` or `designer`.
- A guest's plan stays in the browser until they register and save.
- The studio dashboard (`studio.html`) shows metrics, project cards with a plan thumbnail, search,
  the studio link, invites and recent activity.
- One studio cannot see another studio's data ([security.md](security.md)).

## Built: Phase 2

- Design brief per project: styles (up to 5), colours, budget range and currency, household, lifestyle,
  needs, fixed constraints, existing items to accommodate (`design.html`).
- Finish selections per room and surface (floor, walls, ceiling, cabinets) from a fixed catalog of styles
  and materials.
- Inspiration and existing-item images (JPEG, PNG, WebP, 5 MB, 30 per project) in private storage, shown
  through short-lived signed URLs, and a moodboard of images, styles and materials with notes and order.
- AI consultant (`consultant.html`): OpenAI `gpt-5-mini`, answers from the project's brief, finishes and
  plan summary, recommends only and never edits the plan. One private conversation per user and project,
  30 messages per user per day. The editor also has a Consultant side panel (several sessions per project,
  streamed markdown replies, context: whole plan, a room or the selected object, saved or unsaved plan).
- The client and the studio's designers see the same brief, finishes and moodboard; the conversation is
  private to the user who held it.

## Built: client tasks

- The studio's designer asks the client for something ("Measure the bedroom"), with optional details
  (`tasks.html`). The client marks it done with an optional note ("3.40 x 2.90 m") or undoes it; the designer
  sees the note, can reopen or delete. The projects list shows how many tasks are open per project.
  Built on the local branch `client-tasks`.

## Built: AI advisor (streaming, Groq)

- A second AI feature next to the consultant. A client asks questions about their own saved project on
  `advisor.html` and the reply is written on screen as it is generated (SSE), through Groq's free tier.
  Nothing is saved. Details and limits: [advisor.md](advisor.md). One live call to Groq
  (`openai/gpt-oss-120b`) has worked; longer answers, the rate-limit path and repeated use have not been
  tried live.

## Built: mobile web version (branch `mobile-web`)

- Every page works from 320 px. A navigation drawer stands in for the sidebar and tabs at 1199 px and below.
- On phones the editor offers view and light edits: arrange furniture, rename rooms, undo and save. Walls, doors
  and windows are changed on a tablet or computer ([design.md](design.md#phones)).

## Preview only

- Studio branding (`branding.html`): logo and three colours applied to a sample client entry page in the
  browser. Nothing is saved, nothing reaches real client pages, and the page is not linked from the app.

## Demo: 3D villa

- `/villa/`, linked from the home page: a stand-alone first-person tour of a two-floor villa (six living and
  bedrooms, two bathrooms, stairs, garden, pool). Not connected to saved projects or the editor.
- Its models and textures are downloaded once by a script ([architecture.md](architecture.md)).

## Built: 3D walkthrough

- A first-person walkthrough of the plan, opened from the editor, including unsaved drafts. View only.
- Keyboard (any layout), drag to look, and on-screen buttons. Walls and windows block, doorways let through.
- Heights are assumed, because the plan stores none ([architecture.md](architecture.md)).

## Built: furniture cutouts (branch `moodboard-cutouts`, not yet merged)

- Each uploaded photo is analysed for furniture (YOLOv8, on CPU). The client sees outlines and a list of
  pieces, or taps a spot the detector missed.
- A chosen piece is cut out with MobileSAM as a transparent PNG and saved as a new image, shown on a
  checkerboard next to the original. "Keep cutout" keeps it; "Try another" and "Close" delete it.
- Limits: 60 cutouts per project (separate from the 30 photos) and 100 cutout runs per user per day.
- The model files are not in git; `backend/scripts/fetch_models.py` downloads them and checks each one's SHA-256.

## Built: product catalog MVP (`catalog_mvp.md`)

- `catalog.html`: 24 mock products in 4 categories; category, price and colour filters; price sorting.
- Favorites, a shopping list with colour, size and quantity, estimated totals, CSV export, PDF through print.
- Draft / Approved status; the client approves. Everything is stored in the browser only.

## Proposed: plan export

In a pull request from a contributor (`../specs/plan-export.md`): a saved plan version downloaded from the editor
as PDF or PNG (A4 or A3, labels, measurements, notices) or DXF for CAD, recorded in studio activity.

## Built: How we move

- The client films a daily route; YOLOv8 in the browser traces it over a still of the room. Client and
  designer pin notes on it. The video stays on the device ([walk-paths.md](walk-paths.md)).

## Built: room scan (branch `feature/room-scan`, not merged yet)

- "In the room" tab on `design.html`: take or choose a photo, YOLOv8 finds furniture and objects, each gets a
  name, category, colour and position; the person checks the list and adds what is right. Items can also be
  added by hand, edited and deleted, grouped by room, and the consultant sees them
  ([architecture.md](architecture.md#room-scan-and-item-list)).

## Built: inspiration analysis (branch `feature/inspiration-analysis`, on top of the room scan)

- Each inspiration image is analysed with YOLOv8 and a colour palette. The Moodboard tab shows a "Style profile":
  the colours the images share, the kinds of furniture that keep appearing, and a button that adds the palette to
  the brief's colours ([architecture.md](architecture.md#inspiration-analysis-and-style-profile)).
## Proposed: item detection

In a contributor's pull request (`../specs/item-detection.md`): the client photographs furniture they own, the
server recognises it, and the items the client keeps go to the brief and to "My items" in the editor palette.

## Not built yet

Saved advisor conversations and suggestions on the plan, renderings, budget, dossier,
task deadlines and notifications, saved and applied studio branding, invitation emails, per-project team permissions, a production database (see [deployment.md](deployment.md)),

## Built: budget and shopping list

- One list per project (`budget.html`): category, room, quantity, unit and unit price; subtotals and a total,
  compared with the brief's budget. Four currencies, no conversion.
- A synthetic sample list, CSV import and export, and a print view. Prices are illustrative, not quotes.
- The client and the studio's designers see and edit the same list.

## Not built yet

Renderings, dossier,
messaging and tasks, saved and applied studio branding, invitation emails, per-project team permissions, deployment,
rate limiting, subscriptions and credits.

## Next

Per the PRD: renderings, version comparison, budget and shopping list, dossier and handoff, messaging, studio branding ([open-items.md](open-items.md) lists what must be settled before production).

Per the PRD: renderings, version comparison, dossier and handoff, messaging and
tasks, studio branding ([open-items.md](open-items.md) lists what must be settled before production).
