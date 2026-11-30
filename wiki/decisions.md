# Decisions

Each line: the decision, who made it, why. Dates are in [log.md](log.md).

## By the user

- **Phase 1 first**, later phases afterwards.
- **AI through Groq's free tier** (decided 2026-11-25; it replaces the first choice, OpenAI). PRD 9.1 says "no paid third-party API integrations"; OpenAI was paid and overrode it, Groq's free tier does not. It is still a hosted third-party service, not an open-source model run by the project. The consultant that upstream added (merged in on 2026-11-26) still uses paid OpenAI, so the product as a whole does not yet follow PRD 9.1 ([open-items.md](open-items.md)). If the free tier is outgrown, a paid plan would bring the conflict back, so that is a decision to take then ([open-items.md](open-items.md)). The advisor's model is `openai/gpt-oss-120b`, chosen by the user from the models in the Groq console for this account (the first choice, `llama-3.3-70b-versatile`, is not available to it: HTTP 404). If its Hebrew proves poor in the live check, the user decides on a change; Claude does not switch models.
- **Reasoning guard for gpt-oss models** (decided 2026-11-25 by the user): `reasoning_effort="low"`, sent only to models whose ID starts with `openai/gpt-oss`, and `MAX_REPLY_TOKENS` raised from 1000 to 4000, so reasoning cannot use up the reply ([advisor.md](advisor.md)).
- **English-only UI** (left to right).
- **Cloud Supabase**, in a new organisation created for this product.
- **UI follows the Stitch project** "AI Interior Design Platform" ([design.md](design.md)).
- **GitHub repository is public.** The user chose to publish with the existing commit author address.
- **YOLOv8 (AGPL-3.0) for furniture detection,** accepted because the repository is public. If the repository
  ever goes private, this needs a new decision or an Enterprise licence ([architecture.md](architecture.md)).
- **Cutouts: 60 per project, separate from the 30 photos.** Cutting out never blocks a photo upload.
- **Stitch screens for later phases stay as references** in `design/stitch/`; the two that match Phase 1 (client portal, studio dashboard) are built with real data only.
- **Working rules** in `CLAUDE.md`: plan first, planning on Opus 5.5 and execution on Sonnet 5.5, three kinds of tests, security review at every stage, commit per finished piece of code, subagents for specialist work, memory in `wiki/`.
- **Tests run in GitHub Actions**, the Supabase-backed ones included. The three Supabase values are kept as secrets of the GitHub environment `ci`; this was the first approved exception to "secrets only in git-ignored files".
- **Hosting on Railway** (2026-11-30, the user): one project with environments `dev` (branch `dev`) and `production` (branch `main`), each with a `backend` and a `frontend` service. Railway service variables are the second approved place for secrets; the user types them into the dashboard. See [deployment](deployment.md).
- **Both Railway environments share the dev Supabase project for now** (2026-11-30, the user), to get deployed first. A separate production project is required before real users ([open-items](open-items.md)).
- **The frontend is served by Caddy from a Dockerfile** (Claude): the site has no build step and its `npm start` calls Python, so auto-detection picks the wrong runtime; Caddy also produces `js/config.js` from variables and sends the security headers a meta tag cannot.

- **Advisor: the conversation is not saved** in the database for now. Retention and consent stay open ([advisor.md](advisor.md)).
- **Advisor: only the client who owns the project** can use it; the studio's designers cannot.
- **Advisor: its own page** `advisor.html`, reached from a tab in the editor.
- **Advisor notice says what goes to Groq:** each question, the earlier messages, and the project's name, type, room names and room types. It also says OwnDesign does not save the conversation.
- **Advisor: no question, history or reply text in any log or audit row**, enforced by a test.
- **Advisor RTL styles stay on the advisor page** (`frontend/css/advisor.css`, all under `body.advisor`; `app.css` unchanged), because another team owns Hebrew RTL.
- **`apiStream` in `frontend/js/api.js`** carries the advisor's streaming request, so token handling and error envelopes stay in one place. It was not in the first plan; the user approved it.
- **Advisor pull requests** first went to the user's own fork, base branch `dev` (PRs #1 and #2), and `main` is untouched. The pull request to the upstream repository (`JonathanZouari/OwnDesign`, base `dev`, where all its open pull requests go) is opened as a **draft** (decided 2026-11-26) and only after the owner approves the text.
- **Keep both AI features** (decided 2026-11-26): the streaming Groq advisor and upstream's saved-chat OpenAI consultant stay side by side. The draft pull request states the overlap so its author decides whether to merge, replace or fold one into the other. The advisor's page, tab and messages are named "AI Advisor" so the two do not share a name ([advisor.md](advisor.md)).
- **Upstream's four Phase 2 migrations were applied as written** (decided 2026-11-26) to the project linked to the Supabase CLI, after a database review with no critical or high finding. The reviewer's suggested edits were not made, because they are upstream's files; they are in [open-items.md](open-items.md). Before applying, the owner checked in the dashboard that the project has no storage policies.
- **The editor header overflow is accepted** (decided 2026-11-26): the "AI Advisor" tab makes the header overflow sideways by 38 px at about 900 px wide. The owner chose to record it as an open item and not to edit the shared stylesheet.
- **Keep the `openai` Python package** as the client, pointed at Groq's OpenAI-compatible endpoint. Only the setting names changed (`GROQ_API_KEY`, `GROQ_MODEL`); no new dependency.

- **Mobile web version: view and light edits in the editor on phones** (PRD §155 left this open). Phones can
  arrange furniture, rename rooms, undo and save. Walls, doors and windows (drawing, moving, resizing, retyping) stay
  on tablet and desktop ([design.md](design.md#phones)). Claude's reading of the decision, after the code review:
  a room is not dragged on a phone either, because that moves its walls.
- **Phone layouts are adapted from the existing Stitch screens**, with no new mobile screens in Stitch.
- **Phone details, after reviewing screenshots:** the 3D walkthrough is offered on phones; the inspector sheet
  reopens for each newly selected item; the phone notice appears once per browser session; the studio chip is
  hidden below 360 px.
- **Work for the mobile version goes through a fork.** The `mobile-web` branch is pushed to the user's own fork, with a pull request to the
  original repository's `dev`. The user has no write access to the original.
- **A separate Supabase project for this contributor's development and tests**, created with the CLI from the
  migrations and `supabase/config.toml`. The backend suite deletes test accounts, so separate projects keep two developers'
  runs apart.
- **Working rules** in `CLAUDE.md`: plan first, Fable 5.2, three kinds of tests, security review at every stage, commit per finished piece of code, subagents for specialist work, memory in `wiki/`.
- **Tests run in GitHub Actions**, the Supabase-backed ones included. The three Supabase values are kept as secrets of the GitHub environment `ci`; this is the one approved exception to "secrets only in git-ignored files".
- **A separate Supabase secret key for CI**, created and entered by the user, so it can be revoked without breaking local work.
- **The CI check reports only.** No branch protection for now.

- **YOLOv8 for "How we move"** (2026-11-26). The user first picked COCO-SSD to avoid the AGPL licence, then
  asked for YOLOv8 explicitly. See [walk-paths.md](walk-paths.md).

## By Claude (open to change)

- **Product catalog (approved in plan):** currency from the project brief; editing an approved list returns it
  to Draft; state in browser storage; PDF through the browser's print dialog; local SVG silhouettes; only
  non-designers see Approve.
- **2026-11-26: catalog built in the main session**, not by subagents: Fable 5.2 subagents stopped for lack of
  usage credits.

- **Person detection runs in the browser** (2026-11-26), not on the server: the video of a client's home never
  leaves the device, and the backend does not need PyTorch. The cost is speed on weak phones.

- **FastAPI**, managed with `uv`; **no-build frontend** with plain ES modules. Smallest stack that meets the PRD's "Python backend, HTML/CSS frontend".
- **All writes go through the backend with the service key; users have SELECT only.** The approved plan limited the service key to three operations. Widened so geometry validation and the audit trail cannot be bypassed through the Supabase Data API ([architecture.md](architecture.md)).
- **One JSON document per plan version**, in centimetres. The current plan is the latest version; no separate floor-plan table.
- **supabase-js is vendored**, not loaded from a CDN, with a `script-src 'self'` policy. Came out of the security review.
- **Product name "ATELIER"** in the UI, taken from Stitch. The PRD leaves the name undecided.
- **Later-phase widgets shown in Stitch are left out** (credits, budget, compliance badges, cost and floor-plan panels in the AI consultant screen) so the UI shows no fake data. The advisor and the consultant are both built with real data only.
- **Advisor is streaming only.** No separate non-streaming endpoint: it would duplicate the logic.
- **The page sends its own recent turns** (up to 10) with each question, because the server stores nothing.
- **Groq's rate limit (429) is shown as a friendly "busy" message** with its own error code `rate_limited`, not as the generic failure, because it is a wait-and-retry condition. The provider's error text is never forwarded. No automatic retry (`max_retries=0`), as before.
- **Daily advisor quota of 50 questions per user** is a stopgap cost guard that overlaps the "AI cost budget" team's work ([open-items.md](open-items.md)).
- **Phase 2 data model:** the brief is one JSON document per project; finishes and the moodboard are saved as a whole set (delete then insert, not atomic, saving again recovers).
- **Consultant memory policy** (PRD 5.4 leaves it open): messages are stored per project and user, private to that user, capped at 30 a day per user. A failed OpenAI call still uses a slot because it may have been billed.
- **Images go through the backend**, not directly to storage, so type, size, count and access are checked in one place.
- **Client tasks** (user asked for "designer asks, client marks done"): only studio members create and delete;
  only the project's client marks done; either can reopen. No deadlines (the PRD says "if later defined"), no
  notifications yet. A designer's reopen keeps the client's note as context; the client's own undo clears it. The 200-task cap counts done tasks too.

- **Version diff is deterministic and server-side** (`backend/app/diff.py`), matched by stable ids with 1 cm and
  1 degree tolerances. No cache: versions are immutable and a diff of a residential plan takes milliseconds.
- **"Continue from" a version reuses the editor's load-version flow**: it loads as an unsaved edit, Undo goes
  back, saving adds a new version. No separate restore logic.
- **Later-phase widgets shown in Stitch are left out** (AI advisor, credits, budget, compliance badges) so the UI shows no fake data.
- **Pull requests never get secrets**; the full suite runs on push to `dev`/`main` only ([testing.md](testing.md)). Came out of the security review of the CI plan.

## From merged pull requests

Made by outside contributors in their own forks and accepted when the owner had the pull request merged.
A pull request's wiki text may say "the user": that is the contributor's own user, never this project's owner.
Such lines are moved here and reworded when the pull request is merged.

- **A 3D walkthrough in the plan editor** (pull request #14), first person rather than a rotating or isometric
  view. It goes against PRD 3.3, which excluded interactive 3D navigation; the PRD text has not been updated.
- **three.js, vendored**, for the walkthrough, with controls written here (pull request #14). Its ready-made
  controls need an import map, which the `script-src 'self'` policy would block as an inline script.
- **A realistic villa demo** (contributor's pull request): warm country style, two floors, a separate page and
  not an editor feature, free downloaded models that a script fetches instead of committing them. It allows one
  inline import map by hash, which keeps the vendored files unmodified.

## Proposals (not adopted)

- **Version comparison is open to everyone with access to the project**, clients included. It is read only,
  so it follows the project's existing read access. Proposed with pull request #19.
- **Version comparison covers stages 1 and 2 of its spec**; overlay mode and an AI summary wait.

- **Only the invited client may enter through a personal invite** (user, 2026-11-26). The server compares the account's confirmed email, read from Supabase Auth, with the invited address. The address in the email alone is not proof.
- **Client projects need an accepted invite** to that studio (user, 2026-11-26). The public studio link still shows the studio, but a stranger cannot start a project through it. Studio members are exempt.
- **Invites expire after 14 days; a resend carries the same link and renews it; a pending invite can be cancelled** (user, 2026-11-26).
- **Invite emails go through Resend's HTTP API** with the existing httpx client, so no new dependency. The link comes from `APP_URL`, never from the request.
- **Invite history and address correction sit in the "Clients & invites" panel** (user, 2026-11-26), because invites belong to a studio and a project card exists only after acceptance. Project cards show a read-only line about the invite that brought the client in.
- **Correcting an address cancels the original invite and creates a new one with a new link**, both kept in the history and linked by `replaced_by`. One database function does it in one transaction, so a retry returns the same new invite.
- **History statuses show only what the system can verify.** "Client entered the project" needs a project opened by the account that accepted that invite.

## Proposed in the plan export pull request (awaiting the owner)

The contributor's choices for `specs/plan-export.md`; they become decisions only when the owner accepts them.

- **The file is built on the server**, so the export is recorded only after it succeeded and the browser never sends geometry.
- **Studio activity shows the exporter's role**, not a name or email, as for saved versions.
- **A suspended studio can still export** (reading is allowed there).
- **Room names in any Hebrew or Latin text**: font Heebo plus python-bidi (LGPL, used unmodified on the server only).
- **Room areas as the editor computes them**, marked `~` with "Room areas are approximate" (Heebo has no `≈`).
- **The paper size the user picked last is kept** while the editor stays open.

- **Room scan with YOLOv8n in the backend (ONNX, CPU).** The user asked for YOLOv8. ONNX keeps PyTorch out of
  production; the server keeps the existing upload checks in one place. Detections are only suggestions: the
  person confirms each item before it is listed. Items are a structured table, not the brief's free-text field.
- **Inspiration images will be characterised with YOLOv8 plus a colour palette** (user's choice, 2026-11-26),
  after the room scan ships; no style name from the model.
- **Inspiration analysis in the upload request**, best effort. Simpler than a job queue; the cost is about 0.2 s
  per upload and a shared 2-slot limit with room scans. An image left without an analysis gets an "Analyse"
  button.

## Proposed in the item detection pull requests (awaiting the owner)

From `specs/item-detection.md`, section 13; they become decisions only when the owner accepts them.

- **RF-DETR Small (Apache 2.0) instead of YOLOv8**, whose AGPL-3.0 licence would require releasing the whole system or buying a licence.
- **int8 ONNX file in a private Supabase bucket, pinned by SHA-256.** The full file (123 MB) passes both GitHub's and Supabase's per-file limits; int8 is 39 MB and finds the same items.
- **Detection runs in the request**, about 0.1 s per image locally, with the plan-export concurrency limits.
- **Only accepted items are stored**; they go to the brief and to "My items" in the editor palette, never onto the plan by themselves.
- **Confidence threshold 0.4**, "Not sure" below 0.6.

- **Realtime consultant (2026-11-26):** the existing consultant is extended, not replaced. The spec's open questions were decided as: extend `ai_conversations`/`ai_messages`; clients and designers both use it; the editor's unsaved plan is sent as the working plan; several sessions per project; markdown replies through an in-house safe renderer; panel in the editor, `consultant.html` kept. Applying changes to the plan is a later phase and will happen in the browser (existing save flow), never in the backend. Spec and plan: `Consultant_Realtime_Spec.md`, `Consultant_Implementation_Plan.md`.
- **Streamed messages are stored once at the end** because `ai_messages` has update and delete revoked for the service role; an interrupted stream keeps its text and its daily slot.
