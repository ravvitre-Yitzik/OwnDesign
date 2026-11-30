# Testing

Sources: `backend/tests/`, `frontend/tests/`.

```sh
cd backend  && uv run pytest     # unit + integration (real dev Supabase) + browser E2E
cd frontend && npm test          # plan logic, node --test
```

First E2E run needs `uv run playwright install chromium`. Integration and E2E tests are skipped when
`backend/.env` is missing (a test module must not import `app.main` at module level, or collection fails there). They create users at `*@owndesign-test.example.com` and delete them afterwards.

## Suites

| File | Kind | Covers |
|---|---|---|
| `backend/tests/test_geometry.py` | unit, edge | geometry validation: bounds, duplicates, openings outside walls |
| `backend/tests/test_api.py` | integration, edge | auth, studios, invites, projects, versions, isolation, quotas, 413 on chunked upload, studio activity (members only) |
| `backend/tests/test_e2e.py` | end to end, edge | client journey (portal, wizard, editor, sign-up, save, reload); designer journey (studio dashboard metrics, invite, project cards, search, activity, edit a client's project); portal entry points (personal invite, blank canvas, invalid links, markup and long names); eleven advisor tests (below) |
| `backend/tests/test_advisor.py` | unit, edge | the advisor's SSE generator and prompt without Supabase: normal stream, Hebrew and emoji, newlines in text, error before and mid-stream, empty reply, both timeouts, length cap, closing the stream, injection text, input limits, the per-user lock; the real SDK over a canned network (`httpx2.MockTransport`): the Groq URL, key header and request body, Groq settings (missing, empty, spaces, old OpenAI names ignored), chunks without choices or text, the token limit, Hebrew split byte by byte across network chunks, 429 before and after text (with and without `retry-after`, JSON or not) answered with the friendly message and no provider text in events or logs, a limit reported inside an open stream giving the generic message, and the real `Settings` ignoring leftover `OPENAI_*` variables; `reasoning_effort: "low"` sent only to `openai/gpt-oss-*` models (and not to Llama, Qwen or an ID without the prefix) with a 4000-token budget, reasoning text kept out of events and logs, reasoning that uses the whole budget giving the `empty` error, a slow reasoning phase not tripping the first-piece timeout; every logger at DEBUG, failing if a logger outside `app.*` speaks, plus a control that lifts a pin |
| `backend/tests/test_api.py` (advisor section) | integration, edge | who may use the advisor (owner 200; studio designer 403; other studio and other client 404; no or bad token 401; unknown and malformed id), Groq never called for a refusal, invalid input 422 (empty, spaces, 2001 characters in English and Hebrew, null, wrong type, 8001-character turn, 11 turns, body that is not JSON), the longest question and a full history, 503, daily quota and one open reply 429, a Groq 429 as a `rate_limited` event that frees the user for the next question, suspended studio, audit row has no text and is private, no question, history or reply text in logs (including after a 429), the largest request passes the 2 MB body limit, the advisor's and the consultant's daily caps are independent |
| `backend/tests/fake_llm.py`, `backend/tests/e2e_app.py` | helpers | the Groq stand-in, and the real app with a scripted fake that the browser journeys use (`[busy]`, `[busy-late]`, `[flaky]`, `[error]`); the consultant's OpenAI client is switched off there. No test calls Groq or OpenAI |
| `backend/tests/test_coexist.py` | unit, edge | the advisor and the consultant side by side: each configured only by its own settings (the other's do not count), each client carries only its own key to its own host, the consultant's default model does not leak into the advisor, both routes exist |
| `backend/tests/test_design.py`, `test_consultant.py`, `test_e2e_design.py`, `frontend/tests/design-logic.test.js` | upstream | Phase 2: brief, finishes, uploads, moodboard and the consultant (see the 2026-11-23 result below); they need upstream's four Phase 2 migrations applied |

| `backend/tests/test_e2e.py` | end to end, edge | client journey (portal, wizard, editor, sign-up, save, reload); designer journey (studio dashboard metrics, invite, project cards, search, activity, edit a client's project); portal entry points (personal invite, blank canvas, invalid links, markup and long names) |
| `backend/tests/test_e2e_mobile.py` | end to end, edge | phone context (390 px, touch). Phone editor journey (tap select, rotate, undo, drag, furniture, save, reload). Walls and openings read only, room rename without moving walls. Notice dismissal. 767/768 boundary and crossing it mid-draw. Drawer navigation, sign-out and closing (Esc, backdrop, button). Menu after a failed load. Inspector sheet. No sideways scroll at 320/390/767/768 px. Long names and markup at 320 px |
| `frontend/tests/tools.test.js` | unit, edge | editor tools per screen size, `isAllowed`, `isLocked`, `canMove` |
| `frontend/tests/plan.test.js` | unit | plan functions: add, move, remove, undo, rooms from the wizard |
| `backend/tests/test_a11y.py` | accessibility | axe-core on every page, skip link, 320 px reflow, Hebrew statement links and the options widget (no Supabase needed) |
| `frontend/tests/studio.test.js` | unit, edge | dashboard metrics, activity sentences, project filter |
| `frontend/tests/villa.test.js` | unit, edge | villa: every room reachable on foot, stairs, pool and fence, import map policy |
| `backend/tests/test_tasks.py` | integration, edge | tasks: roles (only members create/delete, only the client completes), undo and reopen, ordering, isolation through the API and the Data API, inbox, input limits, malformed ids, double and concurrent completion, 200-task quota incl. parallel creates, suspended studio, database guards |
| `frontend/tests/task-logic.test.js` | unit, edge | task split and order, role actions, form validation, open counts |
| `frontend/tests/sse.test.js` | unit, edge | the SSE parser: a stream cut at every byte, a Hebrew letter split between chunks, CRLF and bare CR, comments, several data lines, an unknown event, an unfinished last event, a body that breaks part-way, an error event with a Hebrew message (whole and byte by byte) |
| `backend/tests/test_walk.py` | integration, edge | walking paths: round trip, point and image bounds, malformed input, notes by both roles, isolation, RLS, quota race, suspended studio |
| `backend/tests/test_e2e_walk.py` | end to end, edge | trace a path from a recorded video (runtime stubbed), notes, designer view, delete, narrow screen, markup as text; bad files; the real YOLOv8 model on a video with nobody in it; stranger and signed-out visitor |
| `frontend/tests/walk.test.js` | unit, edge | path building, YOLOv8 letterbox, tensor input, output decoding and suppression |
| `frontend/tests/plan3d.test.js` | unit, edge | 3D wall boxes, doors, windows, overlapping walls, collision, sharp corners, oversized plans |
| `backend/tests/test_cutouts.py` | integration, edge | detection on upload and its failures, cutouts by box and point, invalid prompts, cutouts of cutouts, access by strangers and suspended studios, daily cap, separate quotas, parallel cutouts at the quota edge, source deletion, data API denies `cutout_requests` (fake vision models) |
| `backend/tests/test_vision.py` | unit, edge, real models | letterbox, NMS, YOLO decoding, image refusal (bombs, truncation, other formats, EXIF), mask to PNG; real detection and cutout when the models are present |
| `backend/tests/test_fetch_models.py` | unit, edge | pinned hashes, skipped download, corrupt file replaced, hash mismatch and empty download refused, partial file removed |
| `backend/tests/test_e2e_design.py` (2 cutout journeys) | end to end | cut with the mouse and keep it, reload; cut with the keyboard then Escape deletes the cutout and returns focus |
| `frontend/tests/design-logic.test.js` (cutout cases) | unit, edge | box and tap mapping, piece under a point, request body refusals, failure copy |

`test_e2e.py` also has the tasks journey: designer adds (empty title refused, markup stays text), client sees
"Tasks (2 open)", completes with a note, reload, 390 px width; designer sees the note, reopens, deletes in two
clicks; a stranger sees nothing.

Advisor browser journeys: the reply growing with the typing indicator and locked input, plus the tab and
the notice (which says Groq and not OpenAI); a Hebrew question and reply laid out right to left next to an
English one; a failed reply and "Try again"; Groq's rate limit before and after some text, with the busy
message and a working retry, and the same for a Hebrew question; a dropped connection and a refused request; input limits and keys; the designer and
other users refused; a phone width with a long unbroken word; the scripted backend never reaching OpenAI
(503 although it holds a made-up key); the editor header with the advisor tab compared with the designer's
view (the known overflow at 900 px, with a cap).

| `backend/tests/test_estimate.py` | integration, edge | budget API: round trip, exact totals, invalid input, statuses, isolation between clients and studios, suspended studio, concurrent saves |
| `backend/tests/test_estimate_db.py` | database, edge | `replace_estimate` atomicity and limits, cascade, read-only RLS, anonymous caller |
| `backend/tests/test_e2e_budget.py` | end to end, edge | budget journeys: build and save, sample, statuses, CSV export and import, invalid input, strangers, designer, suspended studio, links, print, phone width |
| `frontend/tests/budget-logic.test.js` | unit, edge | amounts, parsing limits, budget statuses, CSV export, import and decoding, the example file |

## Required after every change

End to end, regression (both full suites) and edge cases for the change (`CLAUDE.md`, step 5).

## CI

Source: `.github/workflows/ci.yml`. Report only: a red check does not block a merge ([open-items.md](open-items.md)).

| Job | Runs on | What it does |
|---|---|---|
| `frontend` | every push to `dev`/`main`, every pull request | `npm test` |
| `backend` | push to `dev`/`main` only | the full suite, browser journeys included, against the dev Supabase project |
| `backend-unit` | pull requests only | the suite with no secrets: unit tests run, the rest skip (upstream measured 22 passed, 78 skipped before the advisor; this branch after the second merge of `upstream/dev`: 99 passed, 123 skipped, all skips because `backend/.env` is missing, run in a clean worktree with Python 3.14, while CI uses 3.13) |

| `backend-unit` | pull requests only | the suite with no secrets: unit tests run, the rest skip (22 passed, 215 skipped, checked locally without secrets) |

- A pull request never gets secrets, also not from a branch of this repository. A pull request from
  `dev` to `main` still shows the full run, because checks attach to the commit and `dev` was pushed.
- `backend` takes its three Supabase values from the GitHub environment `ci`, which only `dev` and `main`
  may use ([security.md](security.md)). Its first step fails when one is missing, so a missing secret
  cannot turn into a green run of skipped tests.
- `backend` runs are never parallel (concurrency group `supabase-dev`). GitHub keeps one waiting run; a
  newer push replaces an older waiting one, which then shows as cancelled.
- Each session deletes only its own test accounts: every address carries the session's tag
  (`RUN_TAG` in `backend/tests/conftest.py`), and accounts older than six hours are treated as left over
  from a crashed run. Two runs can share the project, but a run that never created an account cannot
  delete one. Runs from before this change still sweep every test account, so a local run can break one
  started by an older checkout.
- Pull requests from forks may wait for "Approve and run" by the owner before any job starts.

Checked on 2026-11-26: a pull request with a failing test showed a red check (`frontend` failed,
`backend-unit` passed, `backend` skipped); a branch that added itself to the push trigger was refused by
the environment ("not allowed to deploy to ci"), with no step run; with the secret key missing, `backend`
failed in its first step. Not yet seen: a green `backend` run. It waits for the CI secret key.

## Last result

2026-11-29, on `moodboard-cutouts` (not pushed): backend 173 passed in one full run with the per-session teardown
(`conftest.py`), frontend 63 passed, locally. The two cutout browser journeys pass locally. CI now fetches the
model files before its tests; that step has not yet run on GitHub.

2026-11-26, villa demo, as run by its contributor on their own Supabase project: frontend 85 passed. Backend:
100 passed in a full run where the new villa journey timed out in a software-drawing browser; the journey was
moved to a browser using the graphics card and passed on its own. The full suite was not run again after that.

2026-11-26, "How we move" (branch `feat/walk-paths`): frontend 71 passed; `test_walk.py` 34 passed;
`test_e2e_walk.py` 3 passed, including the real YOLOv8 model in Chromium. Full backend suite: 133 passed, 1 failed
(`test_client_portal_entry_points`: a Supabase Auth read timeout while creating a test user; passed when run
again alone). A one-off run with the real model on a recorded walker traced the path to within 2 % of where it was
drawn; the screenshots in `design/walk/` come from that run.
2026-11-26, inspiration analysis (branch `feature/inspiration-analysis`): `test_vision.py` and `test_style.py`
47 passed; frontend 93 passed (new `frontend/tests/style-logic.test.js`); without secrets, as CI runs it: backend
69 passed, 138 skipped, 0 errors. **Not run yet:** `test_inspiration_analysis.py` and three new browser journeys
in `test_e2e_design.py` (real model), for the same reason as the room scan below. Two existing journeys now
wait for "Image uploaded, but it could not be analysed…" after uploading a 1 x 1 inspiration image.

2026-11-26, room scan (branch `feature/room-scan`): `test_vision.py` 35 passed (real model on
`tests/fixtures/room.jpg`, a CC0 photo, plus decoding, post-processing, colour, slots and checksum edges);
frontend 40 passed (new `frontend/tests/room-logic.test.js`). **Not run yet:** `test_room_items.py` (scan and
item API, validation, isolation, Data API denial, quota race, suspended studio, consultant context; fake
detector) and the three new browser journeys in `test_e2e_design.py` (real model), because the local
`backend/.env` keys are empty and the `room_items` migration is not applied to the dev project. With empty keys
the integration modules error at fixture setup instead of skipping.

2026-11-26, with the budget and shopping list, locally: backend 237 passed, 0 failed, 0 skipped (before this change: 100 passed), frontend 92 passed (before: 57). Python 3.13 is
needed locally: uv may otherwise pick a newer Python for which `pyyaml` has no prebuilt package.

2026-11-26, after merging pull requests #9, #8 and #14: backend 100 passed (9 browser tests; the guest journey

2026-11-27 (`feat/advisor-on-upstream`, merge `27cdc3f`, upstream's PRs #8, #9 and #14 and its CI file merged in; no new migrations): full backend `222 passed` as is and `222 passed` with `ALLOWED_ORIGINS` set; browser journeys of both files alone `20 passed`; frontend `76 passed` (50 before, plus upstream's `plan3d` and `branding` tests); pull-request simulation in a clean worktree (no `.env`, no `config.js`): backend `99 passed, 123 skipped`, frontend `76 passed`. None failed. Baseline on `7bc6c99` before the merge: backend `222 passed` as is, frontend `50 passed`, both browser files `20 passed`; with `ALLOWED_ORIGINS` set the full backend failed 2 tests once (one was `test_e2e.py::test_designer_opens_studio_invites_and_revises_client_plan`; the other name was not kept) and passed in two reruns, so it is an intermittent failure not yet explained ([open-items.md](open-items.md)). The editor header overflow was measured again after the merge: designer 81 px at 768 px; client 170 px at 768 px and 38 px at 900 px, unchanged by upstream's "3D walkthrough" button.

2026-11-26 (`feat/advisor-on-upstream`, `2cb7762`, upstream merged in, its four migrations applied): full backend `222 passed` with `ALLOWED_ORIGINS` including `http://127.0.0.1:5500` in the environment (as is: `5 failed, 217 passed`, the five failures being upstream's `test_e2e_design.py` on CORS because `.env` lacks that origin); browser journeys of both files alone `20 passed`; frontend `50 passed`. None skipped. Baseline on `dev` before the merge: backend 154 passed, frontend 36 passed.
Before the merge: 2026-11-25 (`feat/advisor-groq`, after the reasoning guard): backend 154 passed (including 12 browser journeys, which also pass on their own), frontend 36 passed. None failed or skipped.
Before the reasoning guard (after the code-review fixes): backend 144 passed, frontend 36 passed.
Baseline run the same day before any change: backend 109 passed, frontend 34 passed.
2026-11-24 (advisor branch, after the hardening commit): backend 109 passed (10 browser journeys), frontend 34 passed. None failed or skipped.
Earlier baseline, 2026-11-19: backend 43 passed (3 browser journeys), frontend 17 passed.

2026-11-26 (upstream, after merging its pull requests #9, #8 and #14, without the advisor): backend 100 passed (9 browser tests; the guest journey
now also walks in 3D), frontend 57 passed, locally. On GitHub: `frontend` green, `backend` not yet run to the
end (see CI), so the 3D step has not yet run on a Linux runner.

2026-11-23 (upstream, before the advisor was merged in): backend 94 passed (incl. 3 browser journeys), frontend 31 passed. New files:

2026-11-26 (history and correction): backend 131 passed, frontend 37 passed. `test_invites.py` grew to 19 tests
(correction kills the old link and keeps both in history, 5 parallel corrections give one invite and one email,
failed send recorded and retried with the same token, only open invites, reuse of an open invite, membership and
malformed input, direct calls to `correct_invite` refused). The designer journey corrects an address in the dialog
and checks both links in fresh browser contexts. Screens checked at 1280 and 390 px.

Earlier the same day,
2026-11-26: backend 122 passed (9 browser journeys included), frontend 33 passed, on a fresh Supabase test
project. New: `backend/tests/test_invites.py` (who may accept, forwards, letter case, unconfirmed address,
expiry and renewal, one open invite per address with 5 parallel requests, cancel rules, double-send guard,
project gate) and `test_invite_email.py` (message escaping, header injection, Resend failures, daily cap). The
`admit` fixture in `conftest.py` gives a test client an accepted invite. The real Resend call was not made: no
key yet.

Earlier,
2026-11-23: backend 94 passed (incl. 3 browser journeys), frontend 31 passed. New files:
`backend/tests/test_design.py` (brief, finishes, uploads, moodboard, isolation, quota, suspended studio) and
`test_consultant.py` (fake OpenAI client: context, privacy, cap, failure, injection, tag escaping);
`frontend/tests/design-logic.test.js`. `backend/tests/test_e2e_design.py` (6 browser tests: client journey for brief, finishes and moodboard with
reload; designer sees the client's data; client-side rejections, markup stays text; stranger and signed-out
visitor; consultant page limits) passes together with `test_e2e.py` (9 browser tests in all). No chat message
reaches OpenAI in the suite; the real call was checked by hand once.

2026-11-26, client tasks, against the new `owndesign-dev` project ([architecture.md](architecture.md)): backend
135 passed, 0 skipped, 0 failed (incl. all of `test_tasks.py` and 10 browser journeys); frontend 37 passed.
Without `backend/.env`, `test_consultant.py` cannot be collected, because it imports the app at module level.

2026-11-26 (version comparison, on a machine without `backend/.env`): backend 39 passed, 79 skipped (need
Supabase), frontend 37 passed. New: `backend/tests/test_diff.py` (17 engine tests: every change kind,
tolerances, angles, rooms, structure, grouping, empty and 1000-item plans), `test_compare.py` (access, other
project's version, same version, malformed input, writes nothing), `test_e2e_compare.py` (4 browser journeys),
`frontend/tests/compare.test.js`. Then run in full against a new development database: backend 133 passed
(browser journeys included), frontend 37 passed. That run caught one bug (the difference view hid version A
one frame late) and three test mistakes.

2026-11-26 (product catalog), on a machine without `backend/.env` or `uv`: frontend 42 passed;
`test_geometry.py` 22 passed. The integration and browser suites did **not** run, including
`test_e2e_catalog.py` as written. Two of its journeys (client, designer) passed in installed Chrome with
`js/api.js` stubbed; the third (tampered storage, stranger) has never run.

2026-11-26, plan export: backend 183 passed locally, frontend 36 passed. New files:
`backend/tests/test_export_layout.py` (geometry and page layout), `test_export_files.py` (PDF, PNG and DXF read
back: page size, orientation, labels, notices, Hebrew, 300 DPI, layers, units, y flip, door arcs in four
directions, largest allowed plan), `test_export_api.py` (each role and format, earlier version, access refused
by project/version pairing and across studios, audit content, no event on failure, malformed stored version,
429, suspended studio, parallel PNG renders), `test_e2e_export.py` (4 browser journeys: client exports each
format and an earlier version, unsaved changes not exported, designer export shown in activity, no button
before a save), `frontend/tests/export-logic.test.js`. Not done: opening the DXF in a CAD program by hand.

Known flaky, not caused by export: `test_e2e_design.py::test_designer_sees_the_clients_brief_materials_and_moodboard`
fails about one run in two with "Element is not attached to the DOM" (4 of 6 on a clean `dev` checkout).
`test_e2e_export.py::test_no_export_button_before_anything_is_saved` failed once in seven full runs under load.
2026-11-26, item detection (branch `item-detection`): backend 163 passed, frontend 61 passed, locally, with the
real model in the local `models` bucket. New files: `backend/tests/test_detection.py` (image loading, pre- and
post-processing, model download and cache checks, the real model on `design/stitch/render-concept-a.jpg` when it is
cached), `test_detection_api.py` (each role, access refused by project/photo pairing and across studios, Data API
isolation and no user writes, brief append and limit, items removed when the brief refuses, older brief schema,
suspended studio, 429, failures), `test_e2e_detection.py` (3 journeys with the real model; skipped when the model is
not in the bucket, so in CI), `frontend/tests/detection-logic.test.js`.

2026-11-26 (branch `mobile-web`, merged with `dev`, on a contributor's own Supabase project): backend 131 passed,
including 31 in `test_e2e_mobile.py` (among them the 3D walkthrough on a phone); frontend 67 passed. A visual check
(screenshots at 320, 390, 768 and 1440 px, viewed by hand) has twice found layout bugs that the tests had missed.
Passing tests do not replace looking at the screens.

Two developers on one Supabase project break each other's runs: each run's teardown deletes every
`*@owndesign-test.example.com` account, including those of a run still in progress. Run the suite only when no other
run is active (the CI open item asks for a separate project for this reason).

## Local setup notes

- On a Windows machine with Application Control, `.venv\Scripts\pytest.exe` can be blocked; `uv run python -m pytest`
  works.
- Do not use `page.wait_for_function("<string>")`: when it has to poll, Playwright evaluates the string, which the pages'
  `script-src 'self'` CSP blocks, and the test fails intermittently. Use `expect(locator)` instead.
- A fresh Supabase project for development: `supabase projects create`, `supabase link`, `supabase db push --remote`, and
  `supabase config push`. The last one turns email confirmation off and sets the redirect URLs from
  `supabase/config.toml`, which the browser tests need. Then fill `backend/.env` and `frontend/js/config.js` from their
  `.example` files.

`backend/.env` needs `ALLOWED_ORIGINS` to include both `http://localhost:5500` and `http://127.0.0.1:5500` (the
journeys use the second). A system-level `OPENAI_API_KEY` overrides the one in `.env`; unset it before starting the backend.
The advisor's own browser backend (`tests/e2e_app.py`) sets the origins itself and switches the consultant off, with a made-up OpenAI key so
that a failure of the switch shows up as 502 and never as a billed call. Upstream's `test_e2e_design.py` does neither: it starts the real
`app.main:app`, so it needs both origins in `ALLOWED_ORIGINS` (set it in the environment of the test command if `.env` lacks it) and
relies on its browser route block to keep consultant messages away from OpenAI; run it with `OPENAI_API_KEY=` empty to be safe.

`python -m http.server` can refuse connections on a loaded machine.

## Realtime consultant

- `backend/tests/test_consultant_context.py`, `_prompt.py`, `_stream.py`, `_wiring.py`: pure, no database or
  network (88 tests, with `test_geometry.py`).
- `backend/tests/test_consultant_sessions.py`: sessions, isolation, cap, streaming against real Supabase
  (needs `backend/.env`; written but not yet run).
- `backend/tests/test_e2e_consultant.py`: the editor panel in Chromium with the API mocked (14 tests, no
  Supabase needed; it creates a temporary `frontend/js/config.js` if none exists).
- `frontend/tests/consultant.test.js`: SSE parser, markdown, panel logic (60 frontend tests in total).
- Not verified: real OpenAI streaming (event types were taken from the SDK), SSE through the Railway proxy,
  answer quality on real plans.

## Not covered

Real touch devices (pinch zoom and touch drag are covered only by Chromium emulation), browsers other than Chromium (no Safari/WebKit), screen readers, load, a studio with
many projects. Code outside `backend/` and `frontend/` is not run by CI.

## Gotchas

- A run of the backend suite deletes its own `*@owndesign-test.example.com` accounts and their studios,
  plus any older than six hours. Accounts created by hand with that domain are removed only when they are
  that old, so do not check pages by hand with them for longer than that.
- Item detection needs the model in the `models` bucket of the Supabase project in `backend/.env`:
  `cd backend && uv run python -m scripts.publish_model --file rfdetr-small-int8.onnx` (see the script's docstring).
  Without it the detection journeys are skipped and the endpoint answers 503.

- Every run of the backend suite deletes all `*@owndesign-test.example.com` accounts and their studios.
  Do not run it while someone is checking pages by hand with such accounts.
- Playwright matches accessible names by substring. A second link containing "Start designing" or a
  second heading containing the studio name breaks the journeys.

## Phase 3 status (2026-11-26)

Run and passing: `backend/tests/test_budget_schema.py` (payload validation), `frontend/tests/budget-logic.test.js`
(frontend total 41). Written but not run, needs `backend/.env`: `backend/tests/test_budget.py` (round trip, suggestions,
stale lines, isolation, Data API denial, suspended studio). No browser E2E for `budget.html` yet.
