# Atelier — AI-assisted interior design platform

Phase 1 of the product described in `Interior_Design_AI_PRD_EN.md`: studios, client entry
(studio link, personal invite, guest trial), a guided room wizard, a 2D floor-plan editor,
immutable plan versions, and tenant isolation. Phase 2 so far: a design brief, finishes and moodboard with
a saved-chat AI consultant (OpenAI), and an AI advisor that streams its replies from Groq (free tier)
(see `wiki/overview.md` and `wiki/advisor.md`).

```
frontend/   Static HTML/CSS/ES modules, no build step. UI follows the Stitch "Architectural Atelier" design system.
            vendor/ holds the official supabase-js browser build (from npm), so no third-party script loads at runtime.
backend/    FastAPI API (Python 3.13, managed with uv).
supabase/   Database migrations and the auth settings this project manages.
```

## How it fits together

- The browser uses `supabase-js` only to sign in. All data goes through the backend API (`/v1/...`).
- The backend **reads** with the caller's JWT, so Postgres row-level security decides what is visible.
- The backend **writes** with the service key, after validating the payload and confirming access with
  an RLS-scoped read. Signed-in users have no write access to the tables at all, so validation and the
  audit trail cannot be bypassed through the Supabase Data API.
- A plan is one JSON document per version (centimetres; see `backend/app/schemas.py` and
  `frontend/js/plan.js`). Saving never overwrites: it adds a version tagged `client` or `designer`.
- A guest's plan lives in the browser (`localStorage`) until they register and save.

## Run locally

Prerequisites: Python 3.13 + [uv](https://docs.astral.sh/uv/), Node 22 (frontend tests only), the Supabase CLI.

1. `backend/.env` — copy `backend/.env.example` and fill in the Supabase URL and keys
   (`supabase projects api-keys --project-ref <ref> --reveal`). To use the AI advisor also add
   `GROQ_API_KEY` and `GROQ_MODEL` (the model has no default); the AI consultant uses `OPENAI_API_KEY`
   (and `OPENAI_MODEL`, default `gpt-5-mini`). Until its settings are set each one answers "not available".
   They stay in `backend/.env`, never in the frontend.
2. `frontend/js/config.js` — copy `frontend/js/config.example.js` and fill in the URL and the **publishable** key.
3. Start both servers:

```sh
cd backend  && uv run uvicorn app.main:app --port 8000
cd frontend && python -m http.server 5500
```

Open <http://localhost:5500>. Create a studio, then open the studio link it shows to try the client journey.

## Villa 3D demo

A stand-alone first-person tour of a two-floor villa with a pool, at <http://localhost:5500/villa/> (also
linked from the home page). It is not connected to saved projects. Download its assets once (about 57 MB,
CC0 from [Poly Haven](https://polyhaven.com), git-ignored):

```sh
cd frontend && npm run villa:assets
```

## Tests

```sh
cd backend  && uv run pytest        # unit + integration (real Supabase) + browser E2E
cd frontend && npm test             # plan logic (node --test)
```

Integration and E2E tests run against the project in `backend/.env`, create throw-away users
(`*@owndesign-test.example.com`) and delete them afterwards. They are skipped when `.env` is missing.
First E2E run needs `uv run playwright install chromium`. No test calls Groq or OpenAI: both are tested
with fakes. Upstream's browser file `tests/test_e2e_design.py` starts the backend without setting origins, so
`ALLOWED_ORIGINS` in `backend/.env` must include `http://127.0.0.1:5500` as well as `http://localhost:5500`. The browser journeys start their own backend on port 8000; if another backend is already
running there, the advisor journeys are skipped.

GitHub Actions runs both suites on every push to `dev` and `main`; a pull request runs the frontend tests and
the backend tests that need no secrets (`.github/workflows/ci.yml`, `wiki/testing.md`).

## Item detection model

"Detect items" on the brief page runs RF-DETR Small (Apache 2.0) on the server. The model file (int8 ONNX, about
39 MB) is not in git: it lives in the private Supabase bucket `models`, and the backend refuses any file whose
SHA-256 differs from `MODEL_SHA256` in `backend/app/detection/model.py`. Without it, detection answers 503 and the
rest of the app works.

```sh
cd backend
uv run python -m scripts.publish_model --file rfdetr-small-int8.onnx   # upload the pinned file to this project
```

To build the file, and for why every environment gets the same file, see `backend/scripts/publish_model.py`.

## Database and auth settings

```sh
supabase link --project-ref <ref>
supabase db push          # applies supabase/migrations
supabase config push      # applies the auth settings declared in supabase/config.toml
```

`supabase/config.toml` currently holds **development** values: email confirmation is off and the
site URL is `localhost:5500`. Production needs confirmation on, custom SMTP, and its own URLs.

## Deployment

Railway, project `atelier`: environment `dev` deploys branch `dev`, `production` deploys `main`, each with a
`backend` and a `frontend` service. Details and rules: [`wiki/deployment.md`](wiki/deployment.md).

## Not in Phase 1

Design brief, moodboards, saved AI conversations, renderings, budget, dossier, messaging and tasks, studio

### After merging the budget feature (Phase 3)

The budget needs one new migration, `supabase/migrations/20261126090000_phase3_budget.sql` (table `budget_items`
and the function `save_budget`). Nothing else changes: the backend and the frontend read the same `backend/.env`
and `frontend/js/config.js` as before, so no new setting is needed.

1. Check what will run: `supabase db push --dry-run` (lists only the new migration if the project is up to date).
2. Apply it **before** starting the new backend: `supabase db push`. Until then only `/v1/projects/{id}/budget...`
   fails; every other route keeps working.
3. Start the backend and the frontend as above and open a project, then **Budget**.
4. Run `cd backend && uv run pytest` (needs `backend/.env`; the budget tests are in `tests/test_budget.py`) and
   `cd frontend && npm test`.

The migration only adds objects; it does not change or delete existing data.

## Not in Phase 1

Renderings, dossier, messaging and tasks, studio

## Budget and shopping list

`budget.html` (linked from the project list and the project pages): one shopping list per project, compared with
the brief's budget, with CSV import and export (example: `frontend/samples/shopping-list-example.csv`) and a
print view. The sample list uses synthetic prices. Needs migration `20261127090000_estimates.sql`.

## Not in Phase 1

Design brief, moodboards, AI consultant, renderings, dossier, messaging and tasks, studio
branding, invitation emails (the designer copies an invite link), per-project team permissions,
Rate limiting, subscriptions and credits.
