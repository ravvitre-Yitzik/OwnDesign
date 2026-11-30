# Open items

Remove an item when it is resolved and note the resolution in [log.md](log.md).

## Needs a product decision

- **Deleting a client account** also deletes their projects, including versions a designer saved. The PRD leaves retention open.
- **Invites** never expire and are not bound to the invited email address.
- **Product name.** "ATELIER" comes from Stitch; the PRD says undecided.
- **PRD text** still says "no paid API", which the OpenAI decision overrides.
- **PRD 3.3** still excludes interactive 3D navigation, which the walkthrough decision overrides.

## Phase 2 gaps

- **Consultant retention and consent.** Conversations are kept without an expiry or a delete action; the brief and plan text go to OpenAI. A privacy notice and a retention rule are needed before production.
- **Spend and storage budgets.** The message cap is per user only; there is no per-studio or global ceiling, no per-studio storage quota (20 projects x 30 images x 5 MB per account), and nothing limits studios per user beyond one owned studio.
- **Thread pool.** The consultant call is synchronous and holds a worker for up to 30 s; many parallel requests could starve other routes. Move to an async client and an in-flight limit.
- **Orphaned image files.** Files of a deleted project or user are queued in `storage_deletions` and removed only the next time an asset is deleted. Needs a scheduled drain.
- **Delete-then-insert saves** of finishes and the moodboard are not atomic.
- **Studio dashboard** does not link project cards to the brief, finishes or moodboard; designers reach them through the editor.
- The editor has no link to the Phase 2 pages at 767 px and below.

- **Hardening (frontend review).** `safeImageUrl` accepts any http(s) host; restrict it to https and the storage origin, with a matching `img-src`.

## Furniture cutouts

- No browser test of the daily-limit (429) and quota (409) messages in the dialog; the backend tests cover the status codes only.
- The app has no dark mode yet, so the dialog's dark-mode behaviour is untested.
- The detector finds COCO furniture only. Lamps, rugs, wardrobes and curtains need an open-vocabulary model (YOLOE or YOLO-World).
- The migration was reviewed by its author, not by the `database-reviewer` subagent that CLAUDE.md names.
- The dialog's phone layout is set by CSS breakpoints and not yet browser-tested at 320 px.
- Model files come from a release on the fork `sharonahovav/OwnDesign`. If the repository moves, the URLs in `fetch_models.py` need updating.
- The `ux-ui-designer` agent named in CLAUDE.md is not installed in this environment. The dialog's spec came from a general-purpose subagent.
- Until the mobile-web session updates its checkout, its test runs still delete every test account.

## Client tasks gaps

- No notification when a task is created or completed; the client finds tasks through the projects list.
- A studio member who is also the project's client sees the designer view only, so cannot mark done in the page (the API allows it).
- The inbox counts open tasks of a suspended studio's projects, which cannot be completed (403).
- A task deleted while the client is completing it answers "already done" instead of "not found"; the page reloads, so it corrects itself.
- Length limits count UTF-16 units in the page and code points in the API, so a title full of emoji can be refused by the page although the API would accept it.

## Studio branding

`branding.html` is a browser-only preview. Still needed: storage and a table for the logo and colours,
owner-only write endpoints with server-side image and colour validation, a tenant-isolation test, applying
the theme on the pages that show the studio, a link from the dashboard, and browser journeys.

From the review of pull request #8, not fixed: the contrast check accepts colours whose derived tokens fail
4.5:1 (text `#747474` on white passes, but the muted text it produces is 3.19:1), which matters once the check
decides what may be saved; the preview holds a second `h1` and a button and link that do nothing; the status
line is rewritten on every colour-picker move; a chosen logo has no pixel-size limit.

## Villa demo gaps

- The home page link is for demonstration; the owner decides whether it stays.
- Without the downloaded assets the page only shows a loading error, and its browser journey is skipped
  (also in CI).
- Poly Haven assets are not pinned to a version or checksum.
- Doorways have no moving doors, there is no swimming, and phones are untested.
- `python -m http.server` can refuse some of the many asset requests on a loaded machine.

## 3D walkthrough gaps

- No collision with furniture, no ceiling, no catalog materials or colours.
- Each box is its own draw call; the largest plans the server accepts may be slow, especially on phones.
  Instancing would fix it. Frame rate on real phones is unmeasured.
- A lost WebGL context is not handled: leave the view and open it again.
- Possibly stuck walking on macOS if a key is released while Cmd is held (unverified).
- From the review of pull request #14, not fixed: holding W or D while leaving the 3D view can pick the wall or
  door tool (key repeat reaches the editor's shortcuts); the oversized-plan guard counts wall cuts, not boxes,
  so the largest legal plan is slow; a failure after the WebGL renderer is created leaks its context and is
  reported as "no WebGL"; if closing the view throws, the editor behind it stays inert; a furniture type named
  `constructor` gives a broken box (`Object.hasOwn` fixes it).

## Version comparison gaps

- **Overlay mode** (two versions on one canvas with opacity) and an **AI summary** of changes are not built.
- **Room grouping** uses the box of a room's walls, so an L-shaped room claims its whole bounding box.
- A room whose walls lie on one line has no area, so its furniture is grouped under "Outside any room".

## Later phases with a Stitch screen waiting

Studio branding, project dossier and export, 3D renderings: designs are in
`design/stitch/` ([design.md](design.md)). Each is built as a real feature in its own phase.

## Before production

- Turn email confirmation on and configure SMTP. While it is off, someone can register with another person's address and it is shown to the designer as the client's email.
- Rate limiting on the API.
- `connect-src` in the content security policy, per environment. The static host now sends headers
  (`frontend/Caddyfile`), so it can go there with the API and Supabase origins from the service variables.
- Sign-out does not invalidate an already issued token before it expires.

## Deployment

See [deployment](deployment.md).

- **A separate Supabase project for production.** Both Railway environments use the dev project, which
  CI and local runs also write to. No real users before this is done; it comes with email confirmation, SMTP
  and the deployed URLs (exact, no wildcards) in `supabase/config.toml`, which today lists localhost only.
- **"Wait for CI" is off**, so a push to `dev` or `main` deploys untested code. Turn it on once the CI
  `backend` job is green, and protect `main`.
- **Service settings are not versioned.** Move them to `.railway/railway.ts` (Railway's infrastructure as code).
- `/docs`, `/redoc` and `/openapi.json` are public on the deployed backend.
- Rate limiting, when it comes, must take the client address from Railway's proxy header.
- The backend starts and reports healthy with placeholder or wrong Supabase values; nothing checks them at boot.

## CI

- **The CI secret key is not set yet**, so `backend` fails in its first step. The user creates a secret key named `ci` in Supabase and stores it as `SUPABASE_SECRET_KEY` in the environment `ci`.
- Make the check required on `main` after some stable runs.
- A separate Supabase project for CI: today CI and local runs share the dev project and delete each other's test accounts.
- Repository settings: allow-list the three actions and require pinning by hash.
- Smaller review notes, not done: the guard step reads the secret values where a presence flag would do; a failed assertion can print a test account's email or part of a token; lint, type check and coverage are not in CI.

## Smaller

- Below 1200 px the sidebar is hidden, so the dashboard's in-page section links are not reachable there.
- The wizard replaces an unsaved draft after a notice only; the portal's blank canvas asks first.
- The dashboard lists every project of the studio on one page; there is no paging yet.
- The dashboard's "no match" message is shown by un-hiding it, which some screen readers announce unreliably.
- `.area`, `.version` and `.wide` are global classes in `app.css` and are easy to collide with.
- Audit event ids are one sequence across all studios, so a member can infer overall event volume.
- Fonts load from Google, which exposes the visitor's IP address to Google.
- The editor's sign in/out button is hidden on phones.
- The coordinate limit is enforced in the editor only by clamping the view.
- Two adjacent rooms from the wizard produce two overlapping walls.
- Commit author address in the published history is the user's personal one (published by the user's choice).
