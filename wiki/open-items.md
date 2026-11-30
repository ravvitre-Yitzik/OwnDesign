# Open items

Remove an item when it is resolved and note the resolution in [log.md](log.md).

## Needs a product decision

- **Deleting a client account** also deletes their projects, including versions a designer saved. The PRD leaves retention open.
- **Product name.** "ATELIER" comes from Stitch; the PRD says undecided.
- **PRD 9.1 and Groq.** Groq's free tier is not a paid API, so the advisor fits "no paid third-party API integrations". It is still a hosted third-party service, while the PRD (9.5) prefers open-source or self-hosted AI. If the free tier is outgrown, a paid plan would conflict with 9.1 again; that needs a decision then.
- **Advisor conversations.** Whether they may be kept, for how long, and consent for AI processing before launch (PRD 5.4 and section 9). Today nothing is kept.
- **Project data sent to Groq.** The advisor sends the project name and type, each room's name and type, counts of walls, openings and furniture, up to 10 earlier messages and the question. The page says so (every item except the counts) and that OwnDesign does not save the conversation. Whether this needs explicit consent is undecided.
- **Overlap with the "AI cost budget" team.** The advisor's 50-questions-per-user-per-day quota (`MAX_QUESTIONS_PER_DAY` in `backend/app/routes/advisor.py`) is a stopgap. It must be reconciled with their budget before the advisor ships beyond dev.
- **Overlap with the "Hebrew RTL" team.** The advisor's RTL rules are local to `frontend/css/advisor.css`. When their global RTL work lands, check the advisor page against it and decide whether those rules move.
- **Two AI features in one product area** (for upstream's author to decide). The streaming Groq advisor and the saved-chat OpenAI consultant differ in provider (free Groq against paid OpenAI, which conflicts with PRD 9.1), memory (nothing saved against saved), cap (50 a day counted from audit events against 30 a day in SQL), audience (owning client against project writers) and privacy wording ("does not save the conversation" is true of the advisor only). Options: keep both, replace one, or fold streaming and Groq into the consultant. See [advisor.md](advisor.md).
- **Other open upstream pull requests** (#2 sharing, tour and project chat; #4 Hebrew RTL and PDF import; #10 EN/HE toggle and RTL layout; #1 and #3 model setup, and others) edit files this work also edits (`editor.html`, `js/editor/main.js`, `js/api.js`, `schemas.py`, `main.py`, the shared test modules, wiki pages). Whichever merges second needs another merge of `upstream/dev`; #4 and #10 are reported as conflicting (checked 2026-11-27). Upstream's #8, #9 and #14 merged on 2026-11-26 and are already merged into this branch. When #4 or #10 lands, check the advisor page in Hebrew and the editor header overflow again.
- **PRD text** still says "no paid API", which the OpenAI decision overrides.
- **PRD 3.3** still excludes interactive 3D navigation, which the walkthrough decision overrides.

## Realtime consultant

- Run `test_consultant_sessions.py` and the existing Supabase suites against a real project; apply migration `20261126090000`.
- Spikes still open: SSE delivery through Railway, and one real OpenAI streaming call.
- Conversations still have no retention rule, delete action or consent notice; more plan data now reaches OpenAI.
- The editor's app bar overflows horizontally at 375 px (not caused by the panel).
- `consultant.html` and the legacy endpoints are kept until the panel has parity; retire them later.
- Phases 2 to 4 (geometry tools, action proposals, retrieval) are not started.

## Phase 2 gaps

- **Consultant retention and consent.** Conversations are kept without an expiry or a delete action; the brief and plan text go to OpenAI. A privacy notice and a retention rule are needed before production.
- **Spend and storage budgets.** The message cap is per user only; there is no per-studio or global ceiling, no per-studio storage quota (20 projects x 30 images x 5 MB per account), and nothing limits studios per user beyond one owned studio.
- **Thread pool.** The consultant call is synchronous and holds a worker for up to 30 s; many parallel requests could starve other routes. Move to an async client and an in-flight limit.
- **Orphaned image files.** Files of a deleted project or user are queued in `storage_deletions` and removed only the next time an asset is deleted. Needs a scheduled drain.
- **Delete-then-insert saves** of finishes and the moodboard are not atomic.
- **Studio dashboard** does not link project cards to the brief, finishes or moodboard; designers reach them through the editor.
- The editor has no link to the Phase 2 pages at 767 px and below.
- **Database review of upstream's four migrations** (2026-11-26, read-only, before they were applied as written; upstream's files, not changed here):
  - medium: a moodboard item's `asset_id` is tied to the asset but not to the same project (`phase2_design.sql:36-47`); the backend checks it in code today. Fix: composite foreign key `(project_id, asset_id)`.
  - medium: `reserve_ai_message` does not check that the conversation belongs to the user, and a `null` cap skips the limit (`ai_message_reservation.sql:5-19`); only the backend (service role) can call it.
  - low: `for update` on `projects` is stronger than needed (`asset_quota.sql:6`, use `for no key update`); `storage_path` check is prefix-only (`phase2_design.sql:30`); `drop function` lacks `if exists` (`drop_release_ai_message.sql:2`); the daily cap resets if a project, studio or user is cascade-deleted; no way to delete an AI message except a cascade (intended); the 30-image cap is per project only; the comment in `consultant.py:21` says "per project and user" but the SQL caps per user.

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


## Mobile web gaps

- **Not tested on real devices** or in Safari/WebKit. Pinch zoom and touch drag are covered only by Chromium emulation.
- On a short phone with the inspector sheet open, the canvas keeps only about 200 px, and the zoom buttons are hidden then (pinch still zooms).
- The drawer is on the design and consultant pages, although their project nav and sign-out are already visible there. It adds only the studio name.
- Same-page links in the drawer (`studio.html#clients`) scroll to the section, but focus returns to the menu button, not to the section.
- On phones the editor's visual order (canvas, sheet, rail at the bottom) differs from its focus order (rail first). This matters for keyboard and switch access.
- After crossing the phone breakpoint, focus on a rebuilt rail button is lost, and a wall being drawn keeps its preview line until the pointer lifts (it is then dropped).
- Disabled later-phase items in the drawer are plain spans with a `title`, which touch screens never show.
- Precision editing on phones (walls, doors, windows) is not offered. Revisit after user testing (PRD §155).
- Duplicate reopens the inspector sheet each time, because the copy is a newly selected item. Making several copies means closing it each time.
- The phone notice covers the top of a small canvas until it is dismissed.
- Not measured: on a short phone in landscape (under 768 px wide), the 3D hint and the walking pad may overlap. Frame rate of the 3D view on real phones is unmeasured (see the 3D walkthrough gaps).

## Budget and shopping list gaps

- **Edits made while a save is in flight are overwritten** when the saved list comes back.
- **No version check between editors:** the client and the designer replace the whole list, and the last save wins.
- **Print** clips long values, because the cells are still single-line inputs.
- **`1.500` is rejected by the page but accepted by the API** (it counts as 1.5 there).
- A comma typed as a quantity is read as the decimal separator (`1,00` is 1; `1,000` is rejected), while the
  CSV import reads `1,000` as one thousand.
- Without a currency in the list, the file or the brief, a CSV import sets ILS, the sample list's currency;
  the brief's own default is USD.
- The studio dashboard does not link to the budget, and the editor header still shows "Dossier & Budget" as coming later.
- **The migration must be applied** to each Supabase project (the CI one included) before the budget tests can pass there.
- The ported diff had no code review of its own: the code was reviewed in its source form before porting.
- CSV import drops an apostrophe that stands before `= + - @` at the start of a value or after a `;`, tab or line
  break (for example `x;'=1` comes back as `x;=1`): it cannot be told apart from the export's formula guard.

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

## Plan export

- **The spec's product decisions are a proposal** until the owner accepts them ([decisions.md](decisions.md)).
- **DXF not yet opened in a CAD program.** The Homebrew LibreCAD cask is disabled (Gatekeeper); the automated tests read the file back with ezdxf only.
- **Activity can be flooded.** Every export adds an audit row and there is no rate limit, so a client can push other events out of the dashboard's latest ten.
- **Export limits are per process.** With several workers, the two-slot and one-per-user limits multiply. An A3 PNG peaks at a few hundred MB.
- **The event is written before the download finishes**, so a client that disconnects mid-download is still recorded.
- **A Hebrew project name gives the file name `plan-vN`**; `filename*=UTF-8''…` would keep it.
- **Scripts other than Hebrew and Latin** (Arabic, Cyrillic) show as empty boxes: Heebo does not cover them.
- **Opening within 1 cm of a wall end** drops the square cap there, so a corner can show a small notch.
- **Room label position** is the room's centre, not the editor's `min(h/2, 60)` from the top.
- **Flaky browser tests**: see [testing.md](testing.md).

## Room scan

- **To finish:** apply `20261126090000_room_items.sql` to the dev project, refill `backend/.env`, run
  `test_room_items.py` and the room journeys, then merge `feature/room-scan` into `dev`.
- **Licence.** YOLOv8 (code and weights) is AGPL-3.0. Fine while the repository is public; a closed hosted
  product needs an Ultralytics licence or another model.
- **Coverage.** COCO knows about 18 home classes: no lamp, rug, wardrobe, shelf or curtain. A model fine-tuned on
  interior photos would fix this.
- **No per-user scan limit** beyond the 30-image quota and the 2-slot limit per process.
- `needs_supabase` skips only when `backend/.env` is missing, not when its keys are empty.

## Inspiration analysis

- **To finish:** apply `20261126120000_asset_analyses.sql` (after the room scan's migration), run
  `test_inspiration_analysis.py` and the new browser journeys with dev keys.
- Analysis runs inside the upload request and shares the 2 slots with room scans: several uploads at once, or
  a scan at the same time, can leave images unanalysed (the person then uses "Analyse"). A background job would fix it.
- The palette names come from a 12-colour list; fine shades (sage, terracotta) are not named.
- "Add colours to the brief" saves the whole brief form as it stands, including unsaved edits on the Brief tab.
- Images uploaded before this feature have no analysis until someone presses "Analyse".
## Item detection (proposed)

- **The owner must upload the model** to each Supabase project (dev, CI, production) with `backend/scripts/publish_model.py`, using one built file: a rebuild gives different bytes and a different SHA-256.
- **Not measured on Railway**: time per image and memory (the model and one decoded photo take a few hundred MB).
- **Photo-to-project link is checked by the backend only**; a composite foreign key could enforce it in the database.
- **Accepting the same photo twice stores the items twice**; the user can remove them.
- **Removing an item leaves its line in the brief text**; the user edits the text.
- **Limits are per process**, like plan export.
- **Retention and consent** for photos and accepted items follow the consultant item above.
- **Only 14 COCO classes**; wardrobes, lamps, rugs and desks need fine-tuning.


## Later phases with a Stitch screen waiting

Studio branding, project dossier and export, 3D renderings: designs are in
`design/stitch/` ([design.md](design.md)). Each is built as a real feature in its own phase. The AI
consultant screen is built twice, as the advisor ([advisor.md](advisor.md)) and as the consultant
(`consultant.html`), both without its sample-data panels.

## How we move

- **YOLOv8 is AGPL-3.0** (code and weights). Fine for this public course repository; a closed commercial
  product needs an Ultralytics Enterprise licence or another model.
- **Speed on phones is not measured.** One-thread WebAssembly; a 30-second video is 150 model runs. WebGPU or
  a smaller input size are the options if it is slow.
- **First trace downloads about 25 MB** (model and runtime), cached by the browser afterwards.
- **Not tested on a real video of a person**: the browser test stubs the runtime for the journey and runs the
  real model only on a drawn video with nobody in it.
- **Videos longer than 30 seconds** are refused in the browser; this branch of the code has no automated test.
- **The note limit (50 per path)** is checked in the API only; parallel requests can pass it by a few.
- Signed picture links expire after 10 minutes; reload the page to renew them.

## Before production

- `connect-src` in the content security policy, per environment. The static host now sends headers
  (`frontend/Caddyfile`), so it can go there with the API and Supabase origins from the service variables.

- Rate limiting on the API (the advisor has its own daily quota and one open reply per user).
- The advisor's one-reply lock is held in memory per server process, so with several workers or replicas it is not shared. The quota is shared (it is counted in the database).
- The quota query filters `audit_events` by actor and action; the only index is on `(studio_id, created_at)`, so it scans. Add an index when the table grows.
- **More live testing of the advisor.** One call to `openai/gpt-oss-120b` worked on 2026-11-25 (streaming, `reasoning_effort: "low"` accepted, a short Hebrew reply with two small wording slips; details in [advisor.md](advisor.md)). The first model, `llama-3.3-70b-versatile`, got a 404 because it is not available to this account. Still to confirm: a long answer against the 4000-token limit, the 429 path, and the Hebrew over more questions. Groq's docs do not say whether reasoning tokens count toward that limit, nor whether a larger requested maximum counts against the shared per-minute token limit; check the console's limits page for this model. Also confirm a closed browser tab stops the reply on a real server, and that Railway's proxy does not buffer SSE.
- Groq's free-tier limits are per organisation, so one user's heavy use can make the advisor answer "busy" to everyone. The numbers for the chosen model are not recorded here; read them from the console's limits page.
- If Groq ever reports a rate limit as an error event inside an open stream (not seen; unknown whether it does), the client gets the generic failure message instead of the "busy" one, because the SDK raises a plain `APIError` for it. Decide after the live check whether to read the event's error code.
- A question that Groq refuses with 429 still counts against the user's 50 a day, because the `advisor.asked` row is written before the stream opens.

- **Turn email confirmation on and configure SMTP (Resend: `smtp.resend.com`).** The invite identity check depends on it: while confirmation is off, Supabase marks every new address as confirmed, so someone can register with the invited client's address and accept the invite. `supabase/config.toml` still holds the dev value.
- Rate limiting on the API.
- `connect-src` in the content security policy, per environment.
- Railway deployment files and environments. Each environment needs its own Supabase project, `RESEND_API_KEY`, `EMAIL_FROM` and `APP_URL`; dev must not be able to email real clients (a test sender, or a Resend key limited to approved recipients).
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

## Accessibility

- **Statement contact details.** The coordinator is named (Yonatan Zuari) but the email (`accessibility@example.com`) and phone (`000-000-0000`) in `frontend/accessibility.html` are invented and labelled as such on the page. Replace them before publishing.
- **Legal review.** The statement follows Kol Zchut's summary; the text of the 2013 regulations was not read.
- **Not done yet:** the dashboard's "no match" message is still un-hidden rather than announced through a live region, signed-in axe runs, axe on signed-in pages, a screen-reader pass.

## Smaller


- The editor is wider than a 375 px phone screen: the "3D walkthrough" button sticks out (seen while testing the budget links).
- Below 1200 px the sidebar is hidden, so the dashboard's in-page section links are not reachable there.
- The wizard replaces an unsaved draft after a notice only; the portal's blank canvas asks first.
- The dashboard lists every project of the studio on one page; there is no paging yet.
- The dashboard's "no match" message is shown by un-hiding it, which some screen readers announce unreliably.
- `.area`, `.version` and `.wide` are global classes in `app.css` and are easy to collide with.
- Audit event ids are one sequence across all studios, so a member can infer overall event volume.
- Fonts load from Google, which exposes the visitor's IP address to Google.
- The editor's sign in/out button is hidden on phones.
- The editor's tabs are hidden below 768 px, so on a phone the "AI Advisor" tab cannot be reached from the editor (nor can upstream's two Phase 2 links); `advisor.html?project=<id>` itself fits a phone.
- **Editor header overflow with the advisor tab.** For a client, the "AI Advisor" tab makes the header overflow sideways by 38 px at 900 px wide, where the designer view (no advisor tab) does not, and by 170 px at 768 px, where the designer view already overflows by 81 px (upstream's own links). Accepted by the owner (2026-11-26); `test_the_advisor_tab_adds_only_the_known_header_overflow` pins the measured amounts and fails if they grow or appear at another width. Measured again on 2026-11-27 after upstream added the "3D walkthrough" button to the context bar: unchanged (81, 170 and 38 px). A real fix is a few lines in the shared `css/app.css` (tighter tab padding under 1200 px) or moving the link to the sidebar.
- Upstream's browser file `tests/test_e2e_design.py` starts the real backend without setting `ALLOWED_ORIGINS`, so on a machine whose `.env` lacks `http://127.0.0.1:5500` five of its six tests fail on CORS (seen on 2026-11-26; all six pass when the variable is set). The advisor's own browser tests set it themselves.
- **An intermittent failure in the full backend run.** On 2026-11-27, on `7bc6c99` before the merge, one full run with `ALLOWED_ORIGINS` set failed two browser tests (`2 failed, 220 passed`; one was `test_e2e.py::test_designer_opens_studio_invites_and_revises_client_plan`, the other name and the error text were not kept); two reruns passed, as did every run after the merge. Cause unknown. If it appears again, run with `-rf` and keep the error lines.
- `wiki/security.md` still says "Secrets only in git-ignored files" in its Phase 1 summary, while `CLAUDE.md` and the CI section say the Supabase values also live in the GitHub environment `ci`. Upstream's line, present before this merge; left unchanged here, to be corrected by whoever owns that page.
- `backend/uv.lock` is upstream's, with `revision = 3`; a newer `uv` writes `revision = 5` and may rewrite it on `uv lock`. `uv lock --check` passes.
- The wording of the advisor page (notices, errors, buttons) has not had a copywriting review, and its layout has not had a design review against the Stitch screen.
- The tests import `httpx2` directly, but it is only a dependency of `openai`, not of this project. If a later `openai` release changes its HTTP library, `backend/tests/test_advisor.py` needs updating.
- The `Settings` class holds `groq_api_key` as a plain string, like the Supabase keys. Consider `SecretStr` for all of them together.
- If a reasoning model ever put its reasoning inside `content` (for example in think tags), the advisor would show it to the user, because only `delta.content` is displayed. `openai/gpt-oss-120b` sends reasoning in a separate `reasoning` field, so this is hypothetical today. The reasoning guard's reviewer raised it; accepted as open (2026-11-25).
- `OPENAI_ORG_ID` and `OPENAI_PROJECT_ID`, if set in the server's environment, are read by the OpenAI SDK and sent as the `OpenAI-Organization` and `OpenAI-Project` headers (checked in the installed SDK, `_client.py`); `OPENAI_CUSTOM_HEADERS` is read from the environment the same way (`lib/_client_auth.py`). The advisor's client is built the same way, so it would send them to Groq. They are identifiers, not secrets, and environment values are trusted, but since the merge they may well be set (the consultant uses OpenAI). Accepted by the owner as open (2026-11-25), still open; not changed.
- Upstream's consultant writes the audit event `consultant.message` with the studio id (`consultant.py:155`). The studio dashboard has no sentence for it (`js/studio-data.js` knows only `project.created` and `plan_version.created`), so the raw action name shows; the activity list holds the latest 10 events, so the chat messages of a studio's users (up to 30 a day per user) can push version events out of it; and designers can tell when the client chatted. The advisor deliberately writes its audit row without a studio. An upstream observation, not changed here.
- `backend/tests/e2e_app.py` keeps the attempt count of each question in a module-level dict (`_attempts`), so re-running a journey against the same server would see its first-attempt failure only once. The journeys use unique questions today.
- `backend/tests/e2e_app.py` builds one fake error with `httpx` and another with `httpx2`; harmless, and the other test modules do the same.
- Test modules import error factories from each other (`tests/test_api.py` from `tests/test_advisor.py`). They could move to `tests/fake_llm.py`.


- The coordinate limit is enforced in the editor only by clamping the view.
- Two adjacent rooms from the wizard produce two overlapping walls.
- Commit author address in the published history is the user's personal one (published by the user's choice).
- Clients who joined through the studio link before 2026-11-26 keep their projects but need a personal invite to start a new one.
- Invite email text includes the studio and client names, which users choose. They are escaped, but a phishing-style studio name would still reach the client from our sender. Consider a subject without the studio name, or reviewing studio names.
- The email hero image (`frontend/img/email-hero.jpg`) bakes in the logo; regenerate it if the logo or photo changes.
- `EMAIL_REDIRECT_TO` must be empty in production (Railway): when set, every invite link goes to that one inbox.

## Product catalog

- Run `cd backend && uv run pytest` on a configured machine; the catalog browser journeys are unverified there.
- No independent code or security review of the catalog (subagents unavailable).
- No sync between devices: a designer sees an approval only in the same browser until there is a backend.


## Phase 3 budget

- **Placeholder prices.** `FURNITURE_PRICES_USD`, `MATERIAL_PRICES_USD` and `CURRENCY_FACTOR` in `backend/app/catalog.py` are rough
  guesses, not benchmarks (PRD open decision 12). They are labelled as estimates in the UI.
- Walls are estimated at 2.5 m high and cabinets at 3 m2; the plan has no height or cabinet geometry.
- The budget save is atomic (database function `save_budget`), but untested until the migration is applied.
- Migration `20261126090000_phase3_budget.sql` is not applied anywhere; no integration or browser test of the budget has run.
- The "Dossier & Budget" placeholders remain in `wizard.html` and `studio.html` (no single project to link to).
- Review findings still open (2026-11-26): a client and a designer saving in turn overwrite each other (no version check);
  changing the brief's currency re-labels saved amounts without conversion; "Add from plan" never refreshes an existing quantity
  and a finish line is not marked stale when its material changes; room area uses the bounding box and ignores openings;
  backend furniture labels differ slightly from the frontend catalog ("Tv unit" vs "TV unit"); no unsaved-changes notice, no CSV export;
  invalid numbers still count as 0 in the live total (the field is now marked invalid).
