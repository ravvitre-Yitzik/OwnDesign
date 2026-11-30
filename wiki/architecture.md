# Architecture

Sources: `backend/app/`, `frontend/js/`, `supabase/migrations/`.

```
frontend/   static HTML + ES modules, no build step
backend/    FastAPI, Python 3.13, uv
supabase/   migrations and managed auth settings
```

## Environments

- **Dev Supabase project `owndesign-dev`**, in the user's own organisation, region eu-central-1 (Frankfurt), free
  plan, created 2026-11-26 with the Supabase CLI. All migrations in `supabase/migrations/` applied with
  `supabase db push --remote`; auth settings from `supabase/config.toml` applied with `supabase config push --remote`.
  The repository is linked to it (`supabase/.temp`, git-ignored).
- Local config: `backend/.env` (URL, publishable and secret keys, allowed origins, OpenAI settings, and
  `SUPABASE_DB_PASSWORD` for the CLI only) and `frontend/js/config.js` (URL and publishable key). Both git-ignored.
- The consultant has no OpenAI key in this environment yet, so its endpoint answers 503 until one is added.
- Hosted CLI commands need `--remote`, and creating or changing hosted resources needs `--yes` when run by an agent.

## Request path

1. The browser signs in with supabase-js (`frontend/js/api.js`). That is its only direct use of Supabase.
2. Every data call goes to the backend at `/v1/...` with `Authorization: Bearer <JWT>`.
3. `backend/app/auth.py` verifies the token and builds a per-request Supabase client carrying it.
4. Responses use the envelope `{success, data, error}` (`backend/app/responses.py`).

## Access model

- **Reads** use the caller's JWT, so Postgres row-level security decides what is visible.
- **Writes** use the service key, after the payload is validated and an RLS-scoped read confirms access.
- Role `authenticated` has SELECT only. Role `anon` has nothing.
- A new table needs: RLS enabled, a SELECT policy, explicit grants, and an isolation test.

## Tables

`studios`, `studio_memberships` (owner or designer; one owned studio per user), `studio_invites`,
`projects`, `plan_versions` (insert only, unique `(project_id, version_no)`), `audit_events` (insert only).
`audit_events` also holds the advisor's `advisor.asked` rows, written with no studio so members never
see them; they are what the daily quota counts ([advisor.md](advisor.md)).

Phase 2 (`supabase/migrations/20261123*`): `project_briefs` (one JSON document per project),
`finish_selections` (unique per room and surface), `inspiration_assets`, `moodboard_items`,
`ai_conversations` (unique per project and user), `ai_messages`, `storage_deletions` (queue of files to remove).
Their SELECT policies go through `projects`, except conversations: only their own user reads them.

Cutouts (`supabase/migrations/20261127090000_asset_cutouts.sql`, applied to the dev project 2026-11-27): `inspiration_assets`
gains kind `cutout`, `source_asset_id` (set null when the photo is deleted) and `detections` (an array of at most 20).
The quota trigger counts photos (30) and cutouts (60) separately. `cutout_requests` has RLS on and no grants to
`anon` or `authenticated`; `reserve_cutout(user, cap)` deletes entries older than a day, then refuses past the cap.

Tasks (`supabase/migrations/20261126090000_project_tasks.sql`): `project_tasks` (open or done, client note,
`done_at`/`done_by`). SELECT through `projects`. Triggers: a 200-per-project cap (done tasks count too) and an
update guard (a task never changes project, author or creation time; `updated_at` is kept current).

Walking paths (`supabase/migrations/20261126130000_walk_paths.sql`): `walk_paths`, `walk_path_notes`, read
through the project. Details: [walk-paths.md](walk-paths.md).
Item detection (`supabase/migrations/20261126120000_owned_items.sql`, proposed): `owned_items` (accepted items only;
SELECT through `projects`; service role may insert and delete but not update), the private bucket `models`, and the
function `append_existing_items` (service role only).

Budget (`supabase/migrations/20261127090000_estimates.sql`): `project_estimates` (one per project: currency),
`estimate_items` (ordered lines, at most 200). Same SELECT rule through `projects`. The list is only written by
the database function `replace_estimate` (service role), which replaces it in one transaction under a
per-project advisory lock.

## Plan geometry

One JSON document per version, validated in `backend/app/schemas.py` and edited by pure functions in
`frontend/js/plan.js`.

```json
{ "schema": 1, "units": "cm", "rooms": [], "walls": [], "openings": [], "furniture": [] }
```

- An opening is positioned by `offset` along its wall, so it moves with the wall.
- Furniture `x`/`y` is the centre.
- Limits: 100 rooms, 1000 of each other kind, coordinates within 100,000 cm, body under 2 MB.

## Product catalog

Client side only. `frontend/js/products.js` (mock data), `shop-logic.js` (pure logic), `pages/catalog.js`.
Only the project and the brief currency come from the API. Favorites, list and status are in `localStorage`
under `od.shop.<projectId>` and re-validated on load. Approval is not server data and must not be trusted
by a future backend.

## Editor

`frontend/js/editor/`: `main.js` (state, tools, keyboard, save), `render.js` (SVG), `pointer.js`
(drag, draw, pan, pinch, wheel), `panel.js` (inspector and versions), `compare.js` (version comparison,
pure helpers in `frontend/js/compare-logic.js`). The whole canvas is redrawn on
each change; the plan object is never mutated.

**3D walkthrough:** `frontend/js/plan3d.js` (pure: wall boxes, collision, start point) and
`editor/view3d.js` (three.js, loaded with `import()` only when opened). three.js 0.180.0 is vendored in
`frontend/vendor/`. Assumed heights in cm: wall 260, door 210, window 90 to 210, eye 160. An opening cuts
every wall lying along it, because adjacent rooms have overlapping walls. Plans needing more than 5000
cuts are refused. No server or database change.

**Villa demo:** `frontend/villa/` (`js/world.js`: the villa as boxes plus walking physics, one rule for
walls, floors, steps and furniture; `js/scene.js`; `js/main.js`). `npm run villa:assets` downloads CC0 models,
textures and a sky from Poly Haven (about 57 MB) into the git-ignored `frontend/villa/assets/`. More three.js
0.180.0 files in `frontend/vendor/three-0.180.0/addons/` import `three` by name, so the page has an import map
allowed by its hash in the content security policy. No server or database change.

## API

Studios, invites, studio activity (`GET /v1/studios/{id}/audit`, the latest 10 audit events, members
only): `backend/app/routes/studios.py`. Invites: create (reuses the open invite for the same address and emails
it), `POST .../invites/{id}/send` (same token, expiry renewed), `POST .../invites/{id}/correct` (cancels it and
invites the corrected address with a new link, through `public.correct_invite`), `DELETE .../invites/{id}`
(cancel), `GET .../invites` (the whole history, newest first, with the last send attempt), public
`GET /v1/invites/{token}`, and `POST /v1/invites/{token}/accept` (the confirmed address must match). Invites
expire after 14 days. Emails: `backend/app/mailer.py` and `invite_email.html`. `create_project` needs an
accepted invite to the studio unless the caller is a member. Projects, versions: `backend/app/routes/projects.py`.
Quotas: 20 projects per client per studio, 500 versions per project.

The advisor (streaming), `POST /v1/projects/{id}/advisor`: `backend/app/routes/advisor.py` (access, quota, lock)
and `backend/app/advisor.py` (prompt, Groq call through `get_llm`, SSE). It is the one route that
answers with a stream (`text/event-stream`) instead of the JSON envelope, and one of two places the backend
calls an external AI service (the other is the consultant, below: OpenAI). The advisor uses Groq, through the
OpenAI SDK pointed at `https://api.groq.com/openai/v1`, a constant in the code. Settings `GROQ_API_KEY` and `GROQ_MODEL` are read from `backend/.env`;
the advisor answers 503 until both are set. The browser reads the stream with `apiStream`
(`frontend/js/api.js`) and `frontend/js/sse.js`, because `EventSource` cannot send a bearer token.
Full description: [advisor.md](advisor.md).

Design assistance (`backend/app/routes/design.py`, `consultant.py`, catalog in `backend/app/catalog.py`):
`GET /v1/catalog`; under `/v1/projects/{id}`: `brief`, `finishes`, `assets`, `moodboard`
(GET and PUT, assets POST and DELETE, `assets/{id}/detect` POST, `assets/{id}/cutout` POST), `consultant/messages` (GET, POST).
Version comparison: `POST /v1/projects/{id}/versions/compare` with `version_a_id` and `version_b_id`. Every write goes through
`_writable_project`, which refuses a suspended studio.

- **Images:** private bucket `project-assets`, no storage policies. The backend checks the file's bytes
  (not the declared type), stores it under `<project_id>/<uuid>.<ext>` and returns signed URLs valid for
  10 minutes. Deleting an asset row, directly or by cascade, queues the file in `storage_deletions`;
  the backend removes queued files after an asset is deleted. The 30-image limit is enforced by a
  database trigger. The body cap is 6 MB for `POST .../assets` only, 2 MB elsewhere.
- **Consultant:** `reserve_ai_message` (database function) takes a per-user lock, counts the user's
  messages of the last 24 hours across all projects, and stores the user message before the paid call.
  The project context goes to OpenAI as a separate, escaped, untrusted input item, not in the
  system prompt. A failed call keeps its slot. The OpenAI client is a FastAPI dependency (`get_openai`)
  so tests replace it. `OPENAI_API_KEY` and `OPENAI_MODEL` are read from `backend/.env`; without a key
  the endpoint answers 503.
- **Consultant sessions and streaming (realtime-consultant branch):** a user holds several sessions per
  project (`ai_conversations` is the session table; migration `20261126090000`). `POST
  .../consultant/sessions/{id}/messages` streams Server-Sent Events (`message_start`, `status`, `token`,
  `message_complete`, `error`). Order: validate everything (project, session ownership, plan source, scope
  ids), then the one-stream-per-user and global in-flight limits, then reserve the daily slot, then stream.
  `ai_messages` is insert-only for the service role, so the assistant message is inserted once at the end of
  the stream with `status` complete, interrupted or error; a closed connection keeps the partial text.
  The legacy `GET/POST .../consultant/messages` still work on the user's latest session.
  Modules: `consultant_context.py` (room outline, area and objects derived from walls: rooms have no
  outline in the plan model; unknown outline means no area is given), `consultant_prompt.py`,
  `consultant_stream.py`. The plan source is either a saved version id or the editor's unsaved working
  plan, validated with `Geometry` and treated as data only.
- **Frontend:** `design.html` (brief, materials, moodboard tabs), `consultant.html`; pure logic in
  `frontend/js/design-logic.js`.

Client tasks (`backend/app/routes/tasks.py`): under `/v1/projects/{id}/tasks`: GET (open first, newest first),
POST (studio members only), `PATCH /{task_id}` with `{status, client_note}` (the client marks done or undoes;
a member reopens), `DELETE /{task_id}` (members only). `GET /v1/tasks` is the client's inbox: open tasks on
projects where the caller is the client. A status change is a conditional update on the current status, so
two simultaneous clicks give one change and one 409. CORS allows PATCH for this. Frontend: `tasks.html`, pure
logic in `frontend/js/task-logic.js`; the projects list shows "Tasks (n open)".

## Version comparison

Read-only comparison of two saved versions, inside the editor page (`frontend/js/editor/compare.js`).

- **Engine:** `backend/app/diff.py`. Matches rooms, walls, openings and furniture by id. Furniture changes are
  `added`, `removed`, `moved`, `rotated`, `resized`, or `modified` (more than one of those, or a type change);
  moving into another room is reported with the move. Rooms, walls and openings are `structural` with
  `detail` added, removed or changed. Tolerances: 1 cm, 1 degree; rotation is compared as an angle (360 = 0).
  Each change carries `box_a`/`box_b` (where it is in each version) and only the properties that changed.
  Changes are grouped by room (the box of the room's walls); a group lists change ids, not copies.
- **Endpoint:** `POST /v1/projects/{id}/versions/compare` reads both versions through RLS and filtered by the
  project, so a version of another project is a 404. Same version twice is 422, a version that no longer
  validates is 422. It writes nothing.
- **View:** side by side (one shared view box, so zoom and pan stay in step) or a difference view (version B
  with removed elements dashed). Summary, filters by type and room, a list by room, before/after details.
  Selecting a change zooms both plans to it. Exit returns to the editor untouched; unsaved edits stay.
- **Styles:** the plan's drawing rules apply to `#canvas` and `.cmp-plan svg` alike. Tones: green added, red
  removed, amber changed, blue structural, always with an icon and a word.

## Plan export

Spec: `../specs/plan-export.md`. Code: `backend/app/exports/` and `backend/app/routes/exports.py`; dialog in
`frontend/js/editor/main.js` with pure helpers in `frontend/js/export-logic.js`.

- `POST /v1/projects/{id}/versions/{version}/export` with `{format: pdf|png|dxf, paper: a4|a3}`. The project is
  read through RLS, the version must belong to that project, and the stored geometry is validated again. The
  browser never sends geometry; unsaved canvas changes are never exported.
- The file is built on the server. The audit event `plan.exported` (`version_no`, `format`, `actor_role`) is
  written only after the file exists; if it cannot be written, no file is sent. Nothing is stored.
- `layout.py` holds the shared geometry, mirroring the editor: walls split at openings with square caps at their
  own ends, door leaf on the normal `(-uy, ux)` with a quarter arc, furniture `translate(x y) rotate(r)`, room
  area as the box around the room's wall centrelines (shown with `~`), wall-length labels from 80 cm,
  de-duplicated by midpoint. The page is A4 or A3 in whichever orientation draws the plan larger.
- PDF: reportlab, font Heebo (OFL, Hebrew and Latin, `backend/app/exports/fonts/`), Hebrew put in display order
  by python-bidi. PNG: the PDF page rasterised by pypdfium2 at 300 DPI (A4 2480 x 3508). PDFium is not
  thread-safe, so every PDFium call holds one lock. DXF: ezdxf, R2010, centimetres, layers `WALLS`, `OPENINGS`,
  `FURNITURE`, `NOTES`, y flipped (plan y grows downward, CAD y upward).
- Two exports at a time per process, one per user; beyond that 429 with `Retry-After`.

- **Walking paths:** `backend/app/routes/walk.py`, `frontend/walk.html`. The person detector (YOLOv8n, ONNX)
  runs in the browser; `walk.html` alone adds `'wasm-unsafe-eval'` to its script policy for WebAssembly.
  See [walk-paths.md](walk-paths.md).

## Room scan and item list

Sources: `backend/app/vision.py`, `backend/app/routes/room.py`, `supabase/migrations/20261126090000_room_items.sql`,
`frontend/js/room-logic.js`, the "In the room" tab of `design.html`.

- **Table `room_items`:** things already in the home, `source` `scan` or `manual`, optional room of the plan, label,
  category (fixed list), colour, confidence, normalised box, note. SELECT through `projects`; a trigger caps 200
  items per project; another stops an item moving project. `asset_id` uses a composite foreign key
  `(asset_id, project_id)` so an item can only point at its own project's photo (`on delete set null`).
- **API** under `/v1/projects/{id}`: `POST scans` (multipart photo, optional `room_id`), `GET/POST items`
  (1 to 50 per call), `PUT/DELETE items/{item_id}`. A scan stores the photo as an `existing_item` image and returns
  detections; nothing is listed until the person confirms. Writes go through `_writable_project`; `store_asset`
  (in `design.py`) is shared by image uploads and scans.
- **Detection:** YOLOv8n (COCO) exported to ONNX, run with onnxruntime on CPU, no PyTorch
  (`backend/models/README.md`, checksum verified on load). 18 COCO classes are kept and mapped to a label and a
  category. Each detection gets the dominant colour of the middle of its box (hex and a name) and a
  left/centre/right position. About 0.15 s per photo on a laptop CPU.
- **Limits:** images are decoded at most 1280 px a side, refused above 16 MP, below 32 px or beyond 20:1;
  at most 2 scans decode or infer at once per process, a caller waits 1 s for a slot, then 503. A project with no
  image slot left gets 409 before the model runs. The upload body cap (6 MB) covers `POST .../scans` too.
- The consultant receives the item list as part of the escaped project context.

## Inspiration analysis and style profile

Sources: `backend/app/vision.py` (`palette`, `analyse`), `backend/app/style.py`, `backend/app/routes/design.py`,
`supabase/migrations/20261126120000_asset_analyses.sql`, `frontend/js/style-logic.js`, the Moodboard tab.

- **Table `asset_analyses`:** one row per inspiration image (`asset_id` primary key, composite foreign key to
  `inspiration_assets (id, project_id)` with cascade): `objects` (label, category, confidence) and `palette`
  (1 to 5 colours: hex, name, share). A trigger allows only `inspiration` images and dates every re-analysis.
  SELECT through `projects`.
- **When:** an inspiration upload is analysed in the same request (YOLOv8 + palette, best effort: a failure leaves
  `analysis: null`, never fails the upload). `POST /assets/{asset_id}/analysis` analyses again from the stored
  file; a result younger than 10 s is returned without running the model.
- **Palette:** the whole image quantised to 5 colours at 96 px; shades with the same name are merged, shares are
  rounded to 0.01 and add up to 1.
- **Style profile:** `GET /style-profile` merges the analyses by colour name, weighted by share (each image weighs
  the same; up to 6 colours; their shares are of all colours, so the top 6 need not add up to 1) and counts in how
  many images each category appears. No style name is guessed. The consultant receives it.
- **Model availability:** `get_detector` returns `None` when the model file is missing or altered and does not
  retry for 60 s; a scan then answers 503, an upload has no analysis.
- **Frontend:** the "Style profile" card on the Moodboard tab; "Add N colours to the brief" merges the palette into
  the brief's colours (up to 8) and saves the brief through the brief's own save path.
## Item detection (proposed)

Spec: `../specs/item-detection.md`. Code: `backend/app/detection/` (model, classes), `backend/app/routes/detection.py`,
`backend/scripts/publish_model.py`; frontend `frontend/js/detection-logic.js`, `design.js` (dialog, "My items" in
the brief) and the editor palette.

- `POST /v1/projects/{id}/assets/{asset_id}/detect`: the project and the "Item I own" photo are read through RLS,
  the stored photo is decoded (JPEG/PNG/WebP only, at most 40 MP, EXIF rotation applied) and the model returns
  boxes, classes and confidences. Nothing is stored. Allowed in a suspended studio (a read).
- `GET/POST /owned-items`, `DELETE /owned-items/{item_id}`: accepted items. POST stores them, then appends one line to
  the brief's existing items through `append_existing_items` (one statement under a row lock, so a brief saved at
  the same moment is not overwritten); if the brief cannot take the line, the items are removed again.
- Model: RF-DETR Small (Apache 2.0) exported to ONNX and quantized to int8 (39 MB), run by ONNX Runtime on CPU. It is
  downloaded once from the bucket, accepted only if its SHA-256 matches `MODEL_SHA256`, and the session is built
  from those same bytes. The cache is a folder only the server user owns. A failed load is not retried for 60 s.
- Only 14 COCO classes are kept (`classes.py`); each maps to an editor furniture type where one exists. The
  browser shows results under 0.6 as "Not sure".
- Two detections at a time per process, one per user; beyond that 429 with `Retry-After`. Same pattern as plan
  export (pull request #26); to be shared once one of them is merged.

  `frontend/js/design-logic.js`. The editor has a Consultant side panel (`js/editor/consultant-panel.js`)
  that reads selection, plan and saved version and never changes the plan. Pure modules:
  `consultant-logic.js`, `consultant-stream.js` (fetch plus stream reader: `EventSource` cannot POST or send
  a Bearer token), `markdown.js` (safe subset, DOM built from text only).

## Phase 3: budget and shopping list

Table `budget_items` (up to 300 lines per project; kind `furniture`, `finish` or `custom`; `ref` is the furniture type or
`roomId|surface`, null for custom; unique per `(project_id, kind, ref)`). Same access model as Phase 2: SELECT through
`projects` RLS, writes by the backend only. `GET/PUT /v1/projects/{id}/budget` (whole-set save, audit `budget.saved`, suspended
studio gets 403), `GET .../budget/suggestions` derives lines from the latest plan and the finishes and saves nothing.
The target range and currency come from the brief. A line whose furniture type or room left the plan is returned with
`stale: true`. UI: `budget.html`, logic in `frontend/js/budget-logic.js`.

## Budget and shopping list

- API (`backend/app/routes/estimate.py`): `GET` and `PUT /v1/projects/{id}/estimate`, `GET /v1/estimate/sample`
  (`backend/app/data/sample_shopping_list.json`, synthetic, ILS; validated when the app starts). `PUT` replaces
  the whole list and goes through `_writable_project`.
- Money is whole currency units, quantities have two decimals; each line is rounded half up, then summed. The
  server returns amounts, totals and the status against the brief's budget (`no_items`, `no_budget`,
  `currency_mismatch`, `under`, `within`, `over`). Nothing is converted between currencies.
- Frontend: `budget.html`, `js/pages/budget.js`, pure logic and CSV in `js/budget-logic.js`. The page repeats
  the arithmetic to show totals while typing. CSV import (up to 1 MB, UTF-8 or windows-1252, comma, semicolon
  or tab) is all or nothing, matches columns by name and changes only the page until saved. Exported cells that
  could run as spreadsheet formulas get a leading apostrophe.
