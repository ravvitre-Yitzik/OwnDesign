# Log

Append-only. Newest at the bottom. Format: `## [YYYY-MM-DD] <type> | <title>`.

## [2026-11-19] plan | Phase 1 scope and approach approved
Read the PRD. The user chose: Phase 1 first, AI later through the OpenAI API, English-only UI, a new
cloud Supabase project. Plan approved: FastAPI + static frontend + Supabase with RLS.
Pages: [overview](overview.md), [decisions](decisions.md).

## [2026-11-19] infra | Supabase dev project created
New organisation `interior-design-platform` with project `interior-design-dev` (eu-central-1),
created with the Supabase CLI. Email confirmation switched off for development.
Pages: [architecture](architecture.md), [open-items](open-items.md).

## [2026-11-19] build | Phase 1 scaffold
Backend routes and geometry schemas, database schema with RLS, 2D plan editor, wizard and pages.
Commit `dd2cb52`. Pages: [architecture](architecture.md).

## [2026-11-19] design | UI aligned to the Stitch design system
The user asked mid-build to use the Stitch project "AI Interior Design Platform". Wizard and editor
follow its two matching screens; other pages follow its design system. Later-phase widgets left out.
Pages: [design](design.md).

## [2026-11-19] build | Dev Supabase wired, shared HTTP pool, E2E journeys, README
Integration tests against the real dev project, two browser journeys, run instructions.
Commit `c592463`. Pages: [testing](testing.md).

## [2026-11-19] security | Code review and security review, findings fixed
Independent code-review and security-review agents. No critical or high security finding. Fixed:
save-dialog bugs, keyboard placement, undo no-ops, vendored supabase-js with CSP, body-size cap for
chunked uploads, per-account quotas, one-owner unique index, suspended-studio writes, sequence grants.
Commit `f4ed029`. Pages: [security](security.md), [open-items](open-items.md).

## [2026-11-19] test | Phase 1 verified
Backend 41 passed (unit, integration, 2 browser E2E). Frontend 13 passed. Dev project left with no
test users or rows. Not tested: real touch devices, browsers other than Chromium.
Pages: [testing](testing.md).

## [2026-11-19] infra | GitHub repository created and made public
`main` and `dev` pushed to `github.com/JonathanZouari/OwnDesign`, default branch `main`. History
scanned for keys before pushing: none. Made public at the user's request.
Pages: [decisions](decisions.md).

## [2026-11-19] docs | CLAUDE.md and this wiki added
Working rules (plan first, Fable 5.2, E2E + regression + edge tests, security review at every stage,
commit per finished piece of code, subagents for specialist work) and the wiki seeded from Phase 1.
Model pinned in `.claude/settings.json`.
Pages: all.

## [2026-11-19] design | All Stitch screens pulled and compared with the app
The Stitch project had grown to eight screens; only two had been pulled. All eight (HTML and a
preview each) and two generated images are now in `design/stitch/`. Wizard and canvas were unchanged
in Stitch. The Stitch PRD document is a shortened copy of the repository PRD with nothing new.
Commit `c01e476`. Pages: [design](design.md).

## [2026-11-19] plan | Integrate the two Phase 1 screens, keep four as reference
Approved by the user: build the client portal and the studio dashboard now with real data only; keep
branding, dossier, AI consultant and renderings as design references until their phases.
Pages: [decisions](decisions.md), [open-items](open-items.md).

## [2026-11-19] build | Studio activity endpoint
`GET /v1/studios/{id}/audit`: latest 10 audit events, members only, read under RLS, metadata limited
to `version_no` and `author_role`. Test written first. Commit `faec162`.
Pages: [architecture](architecture.md).

## [2026-11-19] build | Client portal and studio dashboard rebuilt from Stitch
Built by the `ux-ui-designer` subagent. Portal: guest or account access, wizard or blank canvas,
invite greeting. Dashboard: metrics, project cards with plan thumbnails, search, invites, recent
activity. Code review (no critical or high) led to: a confirmation before a blank canvas replaces a
draft, previews loaded as cards come into view instead of for the first 12 only, invites shown from
the create response, and a fix for sidebar icons clipped by a descendant selector (wizard and editor
were affected too). Commit `173e359`. Pages: [design](design.md), [overview](overview.md).

## [2026-11-19] test | Portal and dashboard verified
Backend 43 passed, including 3 browser journeys; frontend 17 passed. New edge tests found a real
bug before commit: a long unbroken studio name widened the portal on a phone. Fixed in CSS.
Pages: [testing](testing.md).

## [2026-11-19] security | Review of the portal, dashboard and activity endpoint
`security-review` run on the three local commits before pushing. No finding. Checked: endpoint
authorization and RLS, response contents, plan geometry drawn as SVG in another user's browser,
text-only DOM building, the blank-canvas flow, the content security policy on both pages.
Noted, not fixed: audit event ids are sequential across studios.
Pages: [security](security.md), [open-items](open-items.md).

## [2026-11-19] docs | Workflow order corrected in CLAUDE.md
The `security-review` skill reviews local commits against `origin/main`, so the rule is now: commit,
review, then push. Pages: [security](security.md).

## [2026-11-19] docs | Model split: Opus 5.5 plans, Sonnet 5.5 executes
Replaced Fable 5.2 with `opusplan` in `.claude/settings.json`; CLAUDE.md subagent rule updated to match.
Pages: [decisions](decisions.md).

## [2026-11-23] build | Phase 2: brief, finishes, images, moodboard, AI consultant
Backend: three-plus migrations (tables, asset quota trigger, atomic consultant reservation), endpoints for
brief, finishes, assets, moodboard and consultant, tests first. Frontend: `design.html`, `consultant.html`
built by a general-purpose agent from the design system. Commits `90763ab`, `2c7278f`, `8a5bcc2`, `797dcec`,
`5466898`, `f50c0bb`. Pages: [overview](overview.md), [architecture](architecture.md), [decisions](decisions.md),
[design](design.md), [open-items](open-items.md).

## [2026-11-23] security | Review of the Phase 2 backend
Several findings fixed (suspended studios, upload race, consultant cap and context injection); see
[security](security.md).

## [2026-11-23] test | Phase 2 verified
Backend 94 passed, frontend 31 passed. Pages: [testing](testing.md).

## [2026-11-23] security | Review of the Phase 2 frontend
No exploitable finding. Two hardening notes recorded in [open-items](open-items.md). Pages: [security](security.md).

## [2026-11-26] plan | Client tasks
Approved plan: `project_tasks` table, tasks API, `tasks.html`, open-task counts in the projects list, tests of
all three kinds. Work on the local branch `client-tasks` (user's request). Pages: [overview](overview.md).

## [2026-11-26] build | Client tasks: designer asks, client marks done
Migration with RLS, quota and update-guard triggers (reviewed by a database-review agent; its fixes applied, plus
one correction so deleting a user still works); `backend/app/routes/tasks.py`; `tasks.html` (markup and CSS by a
UX agent), `task-logic.js`, links from every project page and the projects list. Code review: one E2E timing race
fixed, a designer's reopen now keeps the client's note; the rest recorded. Commits `03d3331`, `c348d56`,
`882c5f8`, `077daa2`. Pages: [overview](overview.md), [architecture](architecture.md), [decisions](decisions.md),
[design](design.md), [open-items](open-items.md).

## [2026-11-26] security | Review of client tasks
`security-review`: no finding at confidence 8 or above. Pages: [security](security.md).

## [2026-11-26] test | Client tasks, partly verified
Frontend 37 passed. Backend 22 passed, 98 skipped: no `backend/.env` on this machine and the migration is not
applied to dev, so `test_tasks.py` and the tasks journey have not run yet. Pages: [testing](testing.md),
[open-items](open-items.md).

## [2026-11-26] infra | Own dev Supabase project
Created `owndesign-dev` in the user's organisation (eu-central-1, free plan) with the Supabase CLI, after the user
chose organisation, region and name. Applied all 7 migrations and the auth settings, wrote `backend/.env` and
`frontend/js/config.js` from the project's keys without printing them. Pages: [architecture](architecture.md).

## [2026-11-26] test | Client tasks verified against Supabase
Backend 135 passed, 0 skipped (incl. `test_tasks.py` and the tasks browser journey, run for the first time);
frontend 37 passed. Pages: [testing](testing.md), [open-items](open-items.md).

## [2026-11-26] infra | Work moves to the user's fork
The account in use has no write access to the original repository (403), so the user asked for a fork. Remotes:
`origin` is the user's fork, `upstream` the original. `client-tasks` pushed to the fork; the fork's `dev`
fast-forwarded to match `upstream/dev`; its `main` left 12 commits behind until the user asks to move it.
Pages: [open-items](open-items.md).

## [2026-11-26] infra | Fork's main matches the original repository
At the user's request, the fork's `main` was fast-forwarded (no force) from `ff474ae` to `39134d8`, the original
repository's `main`. The fork had no commits of its own on `main`.

## [2026-11-26] infra | Pull request for client tasks
Opened pull request #17 on the original repository: the fork's `client-tasks` into `dev`. It asks for the new
migration to be applied to the dev Supabase project before merging.

## [2026-11-24] plan | AI advisor with live replies
The user asked to add streaming to the AI advisor. There was none: no OpenAI call, endpoint or screen.
Plan approved after four changes: the notice says questions are sent to OpenAI, no question, history or
reply text in any log (with a test), the pull request goes to the user's fork with base `dev`, and the
advisor's RTL styles stay on the advisor page because another team owns Hebrew RTL; the daily quota's
overlap with the "AI cost budget" team goes in open-items. User choices: nothing is saved, only the
owning client, a new page `advisor.html`.
Pages: [advisor](advisor.md), [decisions](decisions.md), [open-items](open-items.md).

## [2026-11-24] build | Advisor core and endpoint
`openai` 3.57.0 added (its signatures checked: `max_completion_tokens`, `AsyncStream.close()`).
`POST /v1/projects/{id}/advisor` streams SSE; owner-only access, a constant system prompt, timeouts, a
length cap, a daily quota, one open reply per user, no conversation text in logs. 32 unit and 22
integration tests, OpenAI faked. Commits `baa3fa9`, `2490bec`. Pages: [advisor](advisor.md),
[architecture](architecture.md).

## [2026-11-24] security | Review of the advisor backend
`security-review` on the two local commits. No finding. Checked: authorization order and RLS, the
service-key uses, prompt construction, SSE framing, logging, the new dependencies.
Pages: [security](security.md).

## [2026-11-24] build | Advisor page and apiStream
`advisor.html`, `js/pages/advisor.js`, `js/sse.js`, `css/advisor.css` (all selectors under `body.advisor`,
`app.css` unchanged) and an "AI Consultant" tab in the editor for the client. `apiStream` was added to
`js/api.js`, which the plan had not listed; the user approved it. A parser bug found by its own test (a
final bare CR was never flushed) was fixed. 17 new frontend tests. Commit `e3d03d3`.
Pages: [advisor](advisor.md), [decisions](decisions.md).

## [2026-11-24] security | Review of the advisor page and apiStream
`security-review` on the page commit. No finding. Checked: where the token is sent, every place reply,
error and project text reaches the DOM, the `?project=` parameter, the CSS and HTML. Process note: the
review sub-task ran two read-only shell commands although told to use file tools only.
Pages: [security](security.md).

## [2026-11-24] test | Advisor browser journeys and regression
First run: all seven new journeys and the three existing ones failed. Cause: the browser opens the site
at `127.0.0.1:5500`, which the backend's default allowed origin (`localhost`) rejects, so every API call
was blocked by CORS. Fixed in the test fixture only (`ALLOWED_ORIGINS` set for the backend it starts;
`.env` not touched). Two further failures were bugs in the new tests (a `.last` locator that follows the
newest element; a text that also sits in a live region). Result: backend 104 passed, frontend 34 passed,
none failed or skipped (baseline 43 and 17). No real OpenAI call was made at any point.
Commit `e9b2c9a`. Pages: [testing](testing.md).

## [2026-11-24] docs | Advisor documented
New page [advisor](advisor.md); updated index, overview, decisions, open-items, architecture, security,
testing, design, `README.md` and `design/stitch/README.md`. Open items added: conversation retention and
consent, project data sent to OpenAI, overlap with the "AI cost budget" and "Hebrew RTL" teams, the
per-process lock, an index for the quota query, running against the real OpenAI API, the tab hidden on
phones, no copywriting or design review of the page, `.env.example` lacking the new variables.
The commit that adds this entry.

## [2026-11-24] lint | Wiki checked after the advisor
Fixed claims the code no longer supports: "AI consultant" under Not built (overview, README, open-items),
"AI advisor left out" (decisions), the Stitch screen's state (design, `design/stitch/README.md`), and the
test counts (testing). Every page is in the index; links checked by reading. Nothing contradicting left.

## [2026-11-24] docs | OpenAI settings listed in .env.example
`backend/.env.example` now lists `OPENAI_API_KEY=` and `OPENAI_MODEL=` (names only). The open item that
said they were missing is removed. Commit `70c17a2`; the wiki fix is the commit that adds this entry.
Pages: [open-items](open-items.md).

## [2026-11-24] security | Branch-wide review of the advisor
`security-review` on all seven local commits. No vulnerability. Five LOW candidates, each checked by its own
false-positive review and none held (1 to 2 out of 10): designer-written room names in the client's prompt,
a notice that understated what is sent, the new dependency set (`httpx2` is the SDK's official HTTP layer),
log pins aimed at the wrong logger names, the key held as a plain string. Two real, non-security findings
came out of the checks: the log pin named `httpx` while the SDK uses `httpx2`, and a stale comment.
Pages: [security](security.md), [open-items](open-items.md).

## [2026-11-24] build | Advisor hardening before push
The user asked for three fixes. Loggers `httpx2` and `httpcore2` pinned to WARNING and the stale comment
corrected, with a test that runs the real SDK over a canned network at DEBUG and fails if a logger outside
`app.*` speaks (and a control that lifts a pin). The notice now lists everything sent to OpenAI (room types
included, since they are sent too). The system prompt says room and project names are data, not
instructions. Backend 109 passed (was 104), frontend 34 passed, none failed or skipped.
Commit `b259ea8`. Pages: [advisor](advisor.md), [testing](testing.md), [decisions](decisions.md).

## [2026-11-24] security | Review of the hardening commit
`security-review` on `b259ea8` only. No vulnerability; seven candidates, all non-findings (the prompt rule
is additive, the pins only reduce logging, the notice is static text and matches what the code sends, the
test key is a dummy). Not reachable and not introduced here: `hpack`/`h2` would log headers at DEBUG only
with HTTP/2 enabled. Open items added: the tests import `httpx2` directly; `SecretStr` for the keys.
Pages: [security](security.md), [open-items](open-items.md).

## [2026-11-24] docs | Advisor wiki updated after the hardening
`security.md`, `open-items.md`, `advisor.md`, `decisions.md`, `testing.md` and this log updated to match
`b259ea8` (notice text, logger pins, prompt rule, test counts, review results). The commit that adds this entry.

## [2026-11-25] plan | Switch the advisor from OpenAI to Groq
The user asked to move the advisor to Groq's free tier because PRD 9.1 says no paid APIs, and to open the
work as a pull request to the fork's `dev` (nothing to the upstream repository). Groq's docs read: base URL
`https://api.groq.com/openai/v1`, OpenAI SDK compatible, `max_completion_tokens` and streaming supported,
production models that stream listed. The user chose `llama-3.3-70b-versatile`, to keep the `openai`
package, and that a poor Hebrew result in the live check means stop and report, not switch. Plan approved.
Pages: [decisions](decisions.md).

## [2026-11-25] test | Baseline before the Groq switch
Before any change: backend 109 passed (10 browser journeys), frontend 34 passed. None failed or skipped.
Pages: [testing](testing.md).

## [2026-11-25] build | Advisor now calls Groq, with a friendly rate-limit message
Settings `GROQ_API_KEY` and `GROQ_MODEL` replace the OpenAI ones; `GroqLlm` uses the SDK with the fixed base
URL; Groq's 429 (`RateLimitError`) becomes the error code `rate_limited` with a fixed "busy" message; the
page notice, `.env.example` and README say Groq. Tests first: the Groq settings, the request the SDK
sends, chunks without text, the token limit, Hebrew split byte by byte, 429 before and after text, wider
input limits at the API, two new browser journeys (English and Hebrew, with retry), the notice, and an SSE
test for a Hebrew error message. Backend 142 passed (12 browser journeys), frontend 36 passed, none
failed or skipped. Commits `d1608be`, `13d81bf`. No real Groq call has been made yet.
Pages: [advisor](advisor.md), [architecture](architecture.md), [overview](overview.md),
[testing](testing.md), [security](security.md), [open-items](open-items.md).

## [2026-11-25] decision | Groq replaces OpenAI as the advisor's provider
Groq's free tier fits PRD 9.1 ("no paid third-party API integrations"); OpenAI did not. Recorded in
[decisions](decisions.md): the provider, the model, keeping the `openai` package, the friendly 429
message. Open items updated: PRD 9.1 and the free tier's limit, per-organisation limits, a 429 still
counting against the daily 50, the live check of the model and its Hebrew.

## [2026-11-25] lint | Code review of the Groq switch, and fixes
One `general-purpose` reviewer (Sonnet, read-only, `git diff dev...HEAD`). No high finding. Verified against
the code and fixed: (1) the SDK raises a plain `APIError` for an error event inside an open stream, so
"rate limit after some text" exists only in the fake; the wiki claimed otherwise and now says so, a test
pins the generic message for that case, and an open item records it; (2) the message said "in a minute"
but Groq also answers 429 for a daily quota, so it now says "in a little while"; (3) a duplicate line in
`tests/e2e_app.py` removed; (4) the old-settings test now uses the real `Settings` class; (5) a vacuous
assertion dropped. Not changed: the shared `_attempts` dict in `tests/e2e_app.py` is fragile if a journey is
re-run against the same server (unique questions today), and the test modules import error factories from
each other. Process note: the reviewer ran `grep -c` on `backend/.env` against the instruction not to open
it; the output was a line count only. Backend 144 passed, frontend 36 passed, none failed or skipped.
Pages: [advisor](advisor.md), [open-items](open-items.md), [testing](testing.md).

## [2026-11-25] security | Reviews of the Groq switch (`dev...HEAD`)
Two reviews, one at a time, both on `git diff dev...HEAD` as the owner asked. (1) `general-purpose` reviewer
with a security brief, finished in about a minute: no vulnerability; candidates rejected (provider text in
logs, `rate_limited` versus `upstream`, base URL override, leftover `OPENAI_*` variables, whitespace key,
retries, key `repr`). It did not touch `.env`. (2) `security-review` skill: it diffs against `origin/main`
and the base cannot be changed, so its analysis ran on a saved copy of the `dev...HEAD` diff; nothing at the
8-of-10 bar, so no false-positive sub-tasks. That sub-task made only three tool calls and did not re-read
`advisor.js`; the first reviewer had. No critical or high finding, nothing to fix before the push.
Pages: [security](security.md).

## [2026-11-25] test | Live check against Groq failed with 404
With the owner's approval, one streaming call through `get_llm()` and `stream_reply` (short Hebrew question,
empty project data, model `llama-3.3-70b-versatile`). Result: Groq answered HTTP 404 (`NotFoundError`) in
0.27 s, no text; the advisor sent the generic error. Nothing secret was printed. Groq's docs (summarised by
a small model) list the model as production and not deprecated, but mark both Llama production models
"Enterprise" / "ContactSales"; this is a possible cause, not confirmed. The Hebrew quality could not be
judged. No second call was made and the model was not changed. Waiting for the owner's decision.
Pages: [advisor](advisor.md), [open-items](open-items.md).

## [2026-11-25] decision | Model changed to openai/gpt-oss-120b
The owner checked the Groq console: `llama-3.3-70b-versatile` is not in this account's model list (that was the
404), `openai/gpt-oss-120b` is. The owner set it in `backend/.env` (not read by Claude). Because gpt-oss
models reason before answering, the owner approved a guard: `reasoning_effort="low"` only for model IDs
starting with `openai/gpt-oss`, and `MAX_REPLY_TOKENS` 1000 to 4000. Pages: [decisions](decisions.md),
[advisor](advisor.md), [open-items](open-items.md).

## [2026-11-25] build | Reasoning guard for gpt-oss models
Tests first (7 failed for the right reasons, 4 more pinned existing behaviour and passed). Then
`backend/app/advisor.py`: `REASONING_EFFORT`, `MAX_REPLY_TOKENS = 4000`, and the model-prefix condition;
`.env.example` example ID. Raw results: backend 154 passed (was 144), browser journeys alone 12 passed,
frontend 36 passed; none failed or skipped. Still no successful live call. Pages: [advisor](advisor.md),
[testing](testing.md).

## [2026-11-25] security | Review of the reasoning guard (`e0b4063..HEAD`)
One reviewer (`general-purpose`, Sonnet, read-only), started once and finished in under a minute; told never to
touch any `.env` file, and it reports it did not. No vulnerability. Two uncertainties, neither a finding:
reasoning inside `content` would be shown to the user, and whether the requested maximum counts against
Groq's shared per-minute limit (already an open item). No critical or high finding, nothing to fix before
the push. Pages: [security](security.md).

## [2026-11-25] test | Live check with openai/gpt-oss-120b succeeded
With the owner's approval, one streaming call through `get_llm()` and `stream_reply` (short Hebrew question,
empty project data, a wrapper that counted chunks and would have printed the error). Groq accepted
`reasoning_effort: "low"` and `max_completion_tokens` 4000; 100 upstream chunks, 8 without text (7 before the
first text); first text after 0.63 s, total 0.77 s; `finish_reason` `stop`; events ended `done`,
`truncated: false`; 213 characters of fluent Hebrew with two small wording slips (Claude's reading; the owner
judges). No key or `.env` content was printed. Not covered: a long answer, the 429 path, repeated
questions. Pages: [advisor](advisor.md), [open-items](open-items.md).

## [2026-11-25] docs | Pull request #2 to the fork's dev
With the owner's go, `feat/advisor-groq` was pushed to the fork `sarah-s-1/OwnDesign` and PR #2 opened to its
`dev` (nothing to the upstream course repository, `main` untouched). The head at that moment was `e7f37f8`
(the same as the local head). Full backend suite 154 passed, frontend 36 passed, none failed or skipped. The
repository has no CI workflows, so no CI run started. The PR body names the why (PRD 9.1), the model
`openai/gpt-oss-120b`, `reasoning_effort` low, 4000 tokens, the live check and the open items. The owner
reviewed every finding of the four reviews and accepted the unfixed ones as open items: the in-stream rate
limit getting the generic message, a refused question still counting toward the daily 50, the fragile
`_attempts` dict and the `httpx`/`httpx2` mix in `e2e_app.py`, tests importing factories from each other,
the key as a plain string, a leftover `OPENAI_ORG_ID`, reasoning inside `content`, and the unknown effect of
the requested maximum on Groq's shared per-minute limit. Those not already there were added to
[open-items](open-items.md) in the commit that adds this entry, which also fixes the PR body's statement that
all open items were in that page.

## [2026-11-25] plan | Bring upstream into the advisor work, then a draft pull request to upstream
The owner wanted the fork's work on a new branch with `upstream` merged in, and then a pull request to
`JonathanZouari/OwnDesign`. Read-only GitHub queries (approved) showed upstream `main` and `dev` both at
`39134d8`, 8 commits ahead of the fork's `main` (`472a0ed`), all Phase 2: design brief, finishes, images,
moodboard, four SQL migrations and an AI consultant of its own (paid OpenAI, saved chat). All four open
upstream pull requests target `dev`. Decisions by the owner: keep both AI features and open the pull request
as a draft; merge, never rebase, never push to `main`; apply upstream's migrations only after a database
review. Pages: [decisions](decisions.md), [advisor](advisor.md).

## [2026-11-25] build | Merge of upstream/dev into feat/advisor-on-upstream
`upstream` remote added and fetched (owner's go); baseline on `dev` first: backend 154 passed, frontend 36
passed. `git merge-tree` predicted 14 conflicting files of the 17 changed on both sides, and the merge
confirmed exactly those: 6 code files and 8 wiki pages. Resolved by keeping both sides: both settings blocks
(`groq_*`, `openai_*`), both routers, both schema blocks, both editor links (the advisor tab renamed
"AI Advisor"), `uv.lock` taken from upstream (`uv lock --check` passed; `uv sync --locked` installed one
package, `python-multipart`, with the owner's go), `log.md` interleaved by date. Merge commit `a5f4715`.
Follow-ups: `3a63961` (new `test_coexist.py`, body-limit and independent-cap tests, distinct tab names,
`e2e_app.py` switches the consultant's OpenAI client off), `c87da3a` (the advisor page renamed), `780889f`,
`ef57110`, `2cb7762` (test fixes from the reviews), `a538e7d`, `7a1a7fc` (docs). Pages:
[architecture](architecture.md), [advisor](advisor.md), [decisions](decisions.md), [overview](overview.md),
[testing](testing.md).

## [2026-11-26] security | Database review of upstream's four migrations
One `general-purpose` reviewer (Sonnet, read-only, no `.env`), about 8 minutes: no critical or high finding;
two medium (a moodboard item's asset not tied to the same project; `reserve_ai_message` trusts its
arguments and a `null` cap skips the limit) and six low ones; "safe to apply to a dev project: yes with
these changes". RLS is on for all six new tables plus `storage_deletions`, with SELECT-only policies and tenant
isolation inherited from `projects`; the `SECURITY DEFINER` functions pin `search_path` and are service-role
only; nothing is destructive. The owner chose to apply the files as upstream wrote them (they are upstream's),
so the findings are in [open-items](open-items.md). The owner checked in the dashboard that the project has no
storage policies (`pg_policies` for schema `storage` returned no rows). Pages: [security](security.md).

## [2026-11-26] infra | Upstream's four migrations applied to the linked project
`supabase migration list --linked` (output filtered to version rows, nothing else printed) showed only the two
Phase 1 migrations applied. `supabase db push --linked --dry-run` listed exactly the four Phase 2 files;
after the owner's explicit go the real push applied them (exit 0), and the list then showed all 6 applied on
both sides. No schema change was made by Claude beyond applying upstream's files as written.
Pages: [decisions](decisions.md).

## [2026-11-26] test | First run on the merged branch
Backend 216 passed, 5 failed: all five in upstream's `tests/test_e2e_design.py`. Cause, shown by re-running
those tests with `ALLOWED_ORIGINS` set in the environment (6 passed): upstream's fixture starts the backend
without the origins the browser needs, so `ALLOWED_ORIGINS` in `backend/.env` must include
`http://127.0.0.1:5500` (a setup requirement upstream's own wiki states). Not a code defect.
Pages: [testing](testing.md), [open-items](open-items.md).

## [2026-11-26] lint | Code reviews of the merge, four runs, and their fixes
Four `general-purpose` runs (Sonnet, read-only), each re-run after code changed. Real defects found and fixed:
the advisor page, tab and messages still said "AI Consultant" next to upstream's feature (`c87da3a`); false
statements in the wiki and README after the merge (`a538e7d`); the scripted backend's OpenAI isolation now
proven by a made-up key (502 if the override fails, 503 if it works); a header-overflow comparison test that
had limits too tight and a check that could never fail (removed); a server-shutdown race in the test fixture.
Found and accepted by the owner as open items: the editor header overflows by 38 px at about 900 px with the
advisor tab (the designer view, without it, does not); upstream's consultant audit event and stale comment.
The last two runs found nothing at medium or high. Pages: [open-items](open-items.md), [testing](testing.md).

## [2026-11-26] security | Reviews of the merge: no vulnerability
One security reviewer (`general-purpose`, Sonnet, read-only, told never to touch any `.env` file) and the
`security-review` skill's analysis (it diffs against `origin/main`, which here would include all of upstream's
code, so it ran on a saved diff of the merge resolution and follow-ups). Neither found a vulnerability. The
reviewer's one unverified claim, that an explicit `base_url` beats `OPENAI_BASE_URL`, was checked in the
installed SDK: only `None` falls back to the environment. The same SDK file also reads `OPENAI_CUSTOM_HEADERS`
(added to the existing open item). No reviewer reported touching a `.env` file. Pages: [security](security.md).

## [2026-11-26] test | Pre-push gate on the merged branch (`2cb7762`)
Raw results, tree clean, ports 8000 and 5500 free: full backend as is `5 failed, 217 passed` (the five
upstream browser tests above); full backend with `ALLOWED_ORIGINS` set `222 passed`; the browser journeys of
both files alone `20 passed`; frontend `50 passed, 0 failed, 0 skipped`. Baseline on `dev`: backend 154
passed, frontend 36 passed. Nothing is pushed. Pages: [testing](testing.md).

## [2026-11-26] docs | Branch pushed, draft pull request to upstream
With the owner's go, `feat/advisor-on-upstream` was pushed to the fork (remote tip `3a38a8f`, plain push, no
force; the fork's `main` stays at `472a0ed`). The owner reviewed every finding of every review and accepted
the unfixed low and medium ones as listed (all are in [open-items](open-items.md)). The owner approved the
text of the pull request, which is opened right after this commit as a **draft** to `JonathanZouari/OwnDesign`,
base `dev`, head `sarah-s-1:feat/advisor-on-upstream`: the two AI features side by side and the four questions
for upstream's author (keep both, the provider and PRD 9.1, the header overflow, the consultant's audit event),
the setup note that `tests/test_e2e_design.py` needs `http://127.0.0.1:5500` in `ALLOWED_ORIGINS`, and the two
medium findings of the migration review. Upstream was still at `39134d8` when the pull request was opened.
Pages: [decisions](decisions.md), [open-items](open-items.md).

The entries from here to the lint entry come with pull request #24 and describe work in the contributor's fork.
"The user" in them is the contributor's own user, and the Supabase project is the contributor's.

## [2026-11-26] decision | Mobile web version scoped
The user chose view and light edits for the editor on phones, layouts adapted from the existing Stitch screens, and a
fork plus pull request because they have no write access to the original repository. Pages: [decisions](decisions.md).

## [2026-11-26] infra | Separate Supabase project for development
The CLI created a new project. `supabase db push --remote` applied the six migrations and `supabase config push` set the auth settings.
The local `.env` and `config.js` were filled in; both are git-ignored. Pages: [testing](testing.md), [decisions](decisions.md).

## [2026-11-26] build | Mobile web version
Editor phone mode (9e90834), navigation drawer and phone layouts for every page (89e0e14), inspector bottom sheet
(0c8b959), mobile browser tests (321fd81). A code review found that on a phone walls and openings could still be edited
through the inspector, and dragging a room moved its walls. Fixed in 2992a42, together with a dismissible notice, the
sheet height on short phones, the editor menu before and after a failed load, the drawer copying links from hidden
sections, and 768 px overflow. The review's remaining low items were moved to [open-items](open-items.md). Pages:
[design](design.md), [overview](overview.md).

## [2026-11-26] test | Mobile web version verified
Backend 119 passed (19 of them in `test_e2e_mobile.py`), frontend 41 passed; the mobile suite passed 3 times in a row. Pages:
[testing](testing.md).

## [2026-11-26] security | Review of the mobile web version
`security-review` on 9e90834, 89e0e14..321fd81 and 2992a42: no findings. Pages: [security](security.md).

## [2026-11-26] test | Visual check in Chromium
Screenshots of every page at 390, 320, 768 and 1440 px (touch context for phones), viewed one by one. Found and fixed in
b164d45:
- at 768–1199 px the tabs pushed the menu button and the brand out of the app bar (the tabs now live in the drawer);
- a selected wall on a phone showed an empty action bar;
- the catalog was squeezed beside an open inspector sheet;
- disabled fields did not look read-only.

The overflow test had missed the first one because the bar clips instead of scrolling. New tests cover all of them.
Backend 123 passed, frontend 41 passed. Pages: [design](design.md), [testing](testing.md).

## [2026-11-26] lint | End of the mobile web phase
Removed open items that were resolved: the editor had no Phase 2 links at 767 px and below, its sign in/out button was hidden on phones, and the
dashboard's section links could not be reached below 1200 px. All three are now reachable through the drawer. Updated the breakpoint line in design.md.
No new pages, so the index is unchanged. The subagents named in `CLAUDE.md` (ux-ui-designer, code-reviewer, e2e-runner) are not installed
in this environment; `general-purpose` with a narrow brief stood in for them.

## [2026-11-26] plan | Tests in GitHub Actions
Plan approved by the user: everything runs in CI, a separate Supabase key for CI, report only.
Pages: [decisions](decisions.md).

## [2026-11-26] security | Review of the CI plan and workflow
Security-reviewer agent on the plan (2 high: branch-limited environment, separate key; both adopted), then
security-reviewer and code-reviewer agents on the file (no critical, high or medium security finding; four small
fixes applied), then `security-review` on the commits: no finding. Pages: [security](security.md),
[open-items](open-items.md).

## [2026-11-26] infra | CI workflow and the `ci` environment
`.github/workflows/ci.yml` with jobs `frontend`, `backend`, `backend-unit`; GitHub environment `ci` limited to
`dev` and `main`, holding the Supabase URL and publishable key. Found on the way: `test_consultant.py` imported
`app.main` at module level, so the suite crashed instead of skipping without settings; fixed. Commits `0150113`,
`dff701b`. Pages: [testing](testing.md), [security](security.md), [decisions](decisions.md).

## [2026-11-26] test | CI verified, except the full backend run
Local: backend 100 passed, frontend 31 passed. Clean clone without settings: 22 passed, 78 skipped. On GitHub:
red check on a pull request with a failing test, refusal of a branch outside the environment's rule, failure on a
missing secret, all as intended. The temporary pull request #25 was closed and its branch deleted. Open: a
green `backend` run, waiting for the CI secret key. Pages: [testing](testing.md), [open-items](open-items.md).

## [2026-11-26] docs | Plan export specification added
The plan export feature specification (PNG, PDF and DXF downloads of a saved plan version, with a
conceptual-plan notice and a studio activity event) added as a raw source at `specs/plan-export.md`.
Technical validation (section 10 of the spec) comes before implementation. Pages: [index](index.md).

## [2026-11-26] docs | Pull request #9 merged: plan export specification
A document only (`specs/plan-export.md`, 145 lines), read in full: no code, no secrets. Its "confirmed product
decisions" are the contributor's; the index line now says so. Conflict in this log resolved by keeping both
sides. Frontend 31 passed; the backend suite was not run for a document. Commits `3a7a741`, `b63440f`.
Pages: [index](index.md).

## [2026-11-26] build | Studio branding preview
`branding.html`: logo upload (PNG, JPG, WebP, 2 MB), four colour presets, custom primary, background and
text colours with a contrast check, live preview. Browser only, nothing saved. Frontend 39 passed; manual
check in Chrome. Backend integration and browser journeys not run (Supabase not configured).
Pages: [overview](overview.md), [design](design.md), [open-items](open-items.md).

## [2026-11-26] build | Pull request #8 merged: studio branding preview
Browser-only preview page (`frontend/branding.html`); nothing saved or sent. Static read, then code-reviewer and
security-reviewer agents: no critical or high finding; nine files, no network, storage or dynamic code; CSP as on
the other pages. One medium note on the contrast check and smaller ones are in [open-items](open-items.md); the
contributor's code was not changed. On the merged tree: backend 100 passed, frontend 39 passed. No browser journey
for the page yet. Commits `2552d1d` (merge) and the two that follow it. Pages: [open-items](open-items.md).

The six entries that follow came with pull request #14 and describe work in the contributor's fork. "The user"
in them was the contributor's own user, and the Supabase project and test run were theirs, not this project's.

## [2026-11-26] decision | 3D walkthrough chosen (in the contributor's fork)
The contributor chose a first-person walkthrough, against PRD 3.3. Pages: [decisions](decisions.md),
[open-items](open-items.md).

## [2026-11-26] build | 3D walkthrough in the plan editor
Tests first for the geometry. Commits `5b50e33`, `3a688e3`, `ed51665`. Pages: [overview](overview.md),
[architecture](architecture.md).

## [2026-11-26] security | Review of the walkthrough, and a code review
No security finding. Code review: sharp-angle walls could be crossed, oversized plans froze the tab, Ctrl+S
did not save in 3D. Fixed in `ff3c9bf`, which also fixes the new browser journey (the page's policy blocks
`wait_for_function`). Pages: [security](security.md).

## [2026-11-26] infra | The contributor's own Supabase project
Created by the contributor for their fork, migrations and auth settings applied. Not this project's database.

## [2026-11-26] test | Walkthrough verified (in the contributor's fork)
Backend 100 passed, frontend 49 passed, as reported by the contributor. Pages: [testing](testing.md).

## [2026-11-26] docs | Walkthrough sent as a pull request
No write access to the repository, so the work goes from a fork to `dev` as a pull request. The local
commits were re-authored before publishing, and the hashes above updated. Pages: [log](log.md).

## [2026-11-26] build | Pull request #14 merged: 3D walkthrough in the plan editor
First-person, view-only walkthrough opened from the editor; three.js 0.180.0 vendored. Before any of it ran: the
vendored files compared by SHA-256 with the npm package (identical), the test and editor changes read, then
code-reviewer and security-reviewer agents: no critical or high finding. One medium and four low notes are in
[open-items](open-items.md); the contributor's code was not changed. Six wiki conflicts resolved by keeping both
sides; the contributor's wiki text spoke of "the user", which was re-attributed
([decisions](decisions.md), "From merged pull requests"). On the merged tree: backend 100 passed, frontend 57
passed. Commits `5bb03bf` (merge), `5c86f5b`. Pages: [decisions](decisions.md), [security](security.md),
[testing](testing.md), [open-items](open-items.md).

## [2026-11-26] test | Pull request #19 reviewed, not merged: version comparison
Code-reviewer and security-reviewer agents, then its tests on a trial merge onto `dev`: frontend 63 passed, its
unit and API tests passed, one of its four browser journeys failed (it asserts on text that the stylesheet
uppercases, and a later step cannot pass). Also confirmed in the code: the details panel renders the text "null",
and the comparison and the 3D walkthrough can be open at once. No security finding in the code; the endpoint
reads through RLS. Its wiki recorded "the app is for customers, not internal designers" as the user's decision;
not adopted. A comment on the pull request lists what blocks it; its base was changed from `main` to `dev`.
Nothing of it is on `dev`.

## [2026-11-30] plan | Deployment to Railway
Plan approved by the user: one project, environments `dev` (branch `dev`) and `production` (branch `main`), a
`backend` and a `frontend` service in each, the dev Supabase project for both for now, secrets typed in by the
user. Pages: [decisions](decisions.md), [deployment](deployment.md).

## [2026-11-30] security | Review of the deployment plan, files and commits
Security-reviewer agent on the plan: no critical, four changes adopted (secrets never through Claude, a key per
environment, pull-request environments off, allow-list image). Code-reviewer agent on the files: no critical or
high; compression, `Cache-Control` and a Python pin added. `security-review` on the branch's commits: no finding.
Pages: [security](security.md), [open-items](open-items.md).

## [2026-11-30] infra | Railway project `atelier`
Deployment files in `39f968f` (`frontend/Caddyfile`, `Dockerfile`, `.dockerignore`, `backend/.python-version`).
A general-purpose agent with the Railway skills created the project, both environments, the four service
instances, their domains and the non-secret variables as references. Railway refused the config-as-code path,
so start command, health checks, watch patterns and restart policy are set on the instances and the
`railway.json` files were removed (`c67280b`). Region moved from the default US West to EU West. Placeholder
variables were created for the four values the user enters. `dev` was fast-forwarded into `main` at the user's
request and pushed. Pages: [deployment](deployment.md), [decisions](decisions.md).

## [2026-11-30] test | Deployment checked from outside
Before the push: backend 100 passed, frontend 57 passed. On `dev`: site and `/js/config.js` 200 with the six
headers and gzip; `/tests/`, `/Caddyfile`, `/Dockerfile`, `/package.json`, `/.dockerignore`, the config template
and an unknown path 404; backend `/health` 200; CORS allowed from the dev frontend only (a foreign origin and
the production frontend refused). On `production` after the merge: frontend 200 with headers, `config.js`
pointing at the production backend, backend `/health` 200. Not done yet: sign-in and data in a browser on the
deployed site, and a protected route without a token; both wait for the user's Supabase and OpenAI values.
Pages: [deployment](deployment.md), [testing](testing.md).

## [2026-11-30] build | Upstream `dev` merged into the fork
Merged `JonathanZouari/OwnDesign` `dev` (`265ae5b`): 3D walkthrough, branding preview, plan export spec, CI,
Railway deployment files. One conflict (`wiki/decisions.md`), resolved by keeping both sides. In upstream entries
"the user" means the upstream repository owner; the Railway project and CI secrets they describe are upstream's.
Frontend 57 passed. Backend 22 passed, 78 skipped (no `backend/.env` on this machine), so the API, tenant
isolation and browser journeys were not run here. Pages: [decisions](decisions.md).

## [2026-11-30] security | Review of the upstream merge before pushing to the fork
`security-review` on `origin/main..dd9ce76` with one read-only subagent: no HIGH or MEDIUM finding. Vendored
three.js blobs match `three@0.180.0` on jsDelivr and unpkg by SHA-256. Not checked: this fork's GitHub settings,
live Railway configuration, the pinned action SHAs and the Caddy image digest. Pages: [log](log.md).

## [2026-11-26] infra | Vision models fetched, pinned and verified
`backend/scripts/fetch_models.py` downloads YOLOv8n (ONNX, attached to the `models-v1` prerelease of
`sharonahovav/OwnDesign`, SHA-256 `497c1849…f4b906`) and the MobileSAM encoder and two decoders
(`Heliosoph/sam-onnx` at a pinned revision, Apache-2.0). Each file is verified before it is used. The MobileSAM
encoder takes raw 0–255 float32 HWC, padded bottom-right, verified on a sample photo. 7 unit tests pass; the real
download passed the hash check. Commit `ef69c36`. Pages: [architecture](architecture.md) (to update in the docs
step), [testing](testing.md).

## [2026-11-26] security | Review of the model fetch
Scope: `ef69c36`. No finding at confidence 8 or higher. Pinned hashes, `.part` files, and a 64 MB cap. Commit
`ef69c36`.

## [2026-11-26] build | Vision module: YOLOv8 detection and MobileSAM cutouts
`backend/app/vision.py`: letterbox, NMS, YOLO decoding (furniture classes, score ≥ 0.4, at most 20), MobileSAM
box or point cutouts as RGBA PNG, a semaphore with two slots and a 10 s wait. 26 module tests pass, including the
real-model tests. Commit `54e3856`.

## [2026-11-26] security | Review of the vision module
Scope: `ef69c36` and `54e3856`. No finding at confidence 8 or higher. Three notes for the route step: check the
file signature, check the asset's access before download, and serve cutouts only through signed URLs.

## [2026-11-26] build | Loader accepts only PNG, JPEG and WebP
Fixed in `load_image` after the review note. 28 vision tests pass. Commit `2933eb4`.

## [2026-11-26] build | Cutout migration written, not applied
`supabase/migrations/20261127090000_asset_cutouts.sql`: kind `cutout`, `source_asset_id`, `detections`, a separate
quota (photos 30, cutouts 60), and `cutout_requests` with `reserve_cutout` (daily cap per user). Commit `0967a65`.
Not applied to the dev Supabase project: it needs database review and the user's approval, and no local Postgres
is available to test it. The SQL is untested.

## [2026-11-27] infra | Cutout migration applied to owndesign-dev; unused project deleted
Applied `20261127090000_asset_cutouts.sql` to the linked dev project `owndesign-dev` with the user's approval.
The CLI lists that project as "production" in its environment label; the repo's dev Supabase project is the same
project. `migration list --remote` now shows the migration as applied. The SQL has not yet had the database
review the plan requires, and no test has run against it yet. The same project's account also held `yumm-ai-demo`,
which the user asked to delete (the name they gave for "catering ai" was not in the account); deleted with the
user's approval. Nothing else was changed in the account.

## [2026-11-26] build | Detection on upload, detect and cutout endpoints
`backend/app/routes/design.py`: upload stores detections (a failure stores the photo without them); `POST /assets/{id}/detect`
and `POST /assets/{id}/cutout` (exactly one box or point, validated by `CutoutBody`). The daily cap answers 429, the cutout
quota 409, busy or missing models 503, nothing to cut 422. Photo counting now ignores cutouts (found by a test). 36 integration
tests in `backend/tests/test_cutouts.py`; the full backend suite passed 171 of 171 at that point. Commit `2de81c5`. Pages:
[architecture](architecture.md), [testing](testing.md).

## [2026-11-26] security | Review of the detection and cutout endpoints
Scope: `2de81c5`. No finding at confidence 8 or higher: access through RLS before service writes, storage paths from the
database row, suspended studios refused, `cutout_requests` closed to signed-in users. Pages: [security](security.md).

## [2026-11-28] build | Cut-out dialog on the moodboard
`f501793`: "Cut out" on each photo (not on cutouts); a modal dialog with outlines, a piece list, tap-to-cut with a keyboard marker,
a confirm view with the original beside the cutout on a checkerboard. Spec written by a general-purpose subagent (the
`ux-ui-designer` agent named in CLAUDE.md is not installed here). Logic tests: 20 of 20 in `design-logic.test.js`.
Deviation from the spec: the backend saves a cutout as soon as it is cut, so "Try another" and "Close" delete it. Pages:
[open-items](open-items.md), [architecture](architecture.md).

## [2026-11-28] test | Two browser journeys for cutting out a piece
`a9ca667` in `backend/tests/test_e2e_design.py`: keep a cutout with the mouse (it survives a reload and has no Cut out button);
cut with the keyboard, then Escape, which deletes the unkept cutout and returns focus. Both pass locally.

## [2026-11-28] infra | CI fetches the vision models before the backend tests
`51620b8`: the backend job runs `scripts.fetch_models`, which checks each file's SHA-256. Not yet run on GitHub.
Pages: [testing](testing.md).

## [2026-11-29] test | Test accounts scoped to their session
`backend/tests/conftest.py`: each session tags its accounts; teardown deletes only those, plus accounts older than six hours.
Checked against the live service: another run's account survived a full run (the check account was then deleted). Full backend
suite: 173 passed. Pages: [testing](testing.md), [security](security.md).

## [2026-11-29] security | Review of the dialog, journeys, CI step and teardown
Scope: `f501793`, `a9ca667`, `51620b8` and the teardown change. No finding at confidence 8 or higher: text-only DOM writes and
`safeImageUrl` for every image source; the CI step runs only on push, with no secrets passed to it and pinned, hashed downloads;
the teardown matches only tagged or stale test-domain accounts. Pages: [security](security.md).

## [2026-11-29] docs | Wiki updated for the cutout work
Pages updated: [architecture](architecture.md) (tables, routes), [overview](overview.md) (furniture cutouts, unmerged),
[decisions](decisions.md) (YOLOv8 licence, cutout quota, deleted-on-discard), [security](security.md), [testing](testing.md)
(suites, last result, teardown), [open-items](open-items.md) (cutout gaps, mobile-web checkout still on the old teardown).
Not pushed; no pull request open.

## [2026-11-26] docs | Existing-item detection specification drafted
A contributor's draft at `specs/item-detection.md`: detect furniture in "Item I own" photos and add accepted items
to the brief. YOLOv8 set aside for its AGPL-3.0 licence; RF-DETR (Apache 2.0) through ONNX Runtime instead.
Local CPU trial on the two Stitch interior images: Nano 0.12 s, Small 0.23 s per image, sofa, chairs and table
found; the ONNX file (116-123 MB) is over GitHub's file limit. Open decisions in section 13. Pages: [index](index.md).

## [2026-11-26] decision | Existing-item detection: the contributor's choices
Model RF-DETR Small; ONNX file in a private Supabase Storage bucket, checked by sha256; detection runs in the
request with the export concurrency limits; accepted items also offered under "My items" in the editor palette;
confidence threshold 0.4 ("Not sure" below 0.6); only accepted items are stored. Specification first, as its own
pull request. All await the owner. Pages: [index](index.md).

## [2026-11-26] build | 3D villa demo (in the contributor's fork)
Stand-alone page at `/villa/`, asset download script, home page link, tests. Chosen by the contributor.
Commits `5ed3396`, `23a8007`, `8b4e691`. Frontend 85 passed; see [testing](testing.md) for the backend run.
Pages: [overview](overview.md), [architecture](architecture.md), [decisions](decisions.md),
[open-items](open-items.md).

## [2026-11-26] security | Review of the villa demo (in the contributor's fork)
No finding. Pages: [security](security.md).

## [2026-11-30] build | `dev` merged into `client-tasks`
Brought the branding preview, the plan export spec, CI and the 3D walkthrough (pull requests #8, #9, #14)
into the client tasks branch. Conflicts were additive only (`app.css`, `log.md`, `open-items.md`,
`overview.md`, `security.md`, `testing.md`); both sides kept. Regression: backend 135 passed (including the
browser journeys), frontend 63 passed. Pages updated: the six above.

## [2026-11-26] plan | Version comparison scope (proposal)
Proposed with pull request #19: comparison open to everyone with access to the project, stages 1 and 2 of its
spec. Recorded as proposals in [decisions](decisions.md).

## [2026-11-26] build | Version comparison
Diff engine, read-only endpoint, comparison view in the editor, on branch `feature/version-comparison`.
Commits `deaa797`, `4248058`, `a0185df`, `03411b4`. Pages: [architecture](architecture.md),
[decisions](decisions.md), [open-items](open-items.md).

## [2026-11-26] test | Version comparison
Backend 39 passed, 79 skipped (no Supabase keys), frontend 37 passed. API and browser tests written, not run.
Pages: [testing](testing.md).

## [2026-11-26] security | Review of version comparison
No high-confidence findings. Pages: [security](security.md).

## [2026-11-26] test | Version comparison on a real database
Merged `dev` into the branch. Full run against the new development project: backend 133 passed, frontend 37
passed. Fixed: version A now hides at once in the difference view; three assertions in
`test_e2e_compare.py`. Pages: [testing](testing.md), [open-items](open-items.md).

## [2026-11-26] build | Review of pull request #19 addressed
Merged the latest `dev`. Fixed: the details panel no longer shows "null"; the comparison and the 3D walkthrough
cannot be open together (each button is disabled while the other view is open, and opening the comparison
closes a walk); a same-version pick cancels an answer still on its way; `groups` lists change ids instead of
repeating the changes. Tests: another studio's designer is refused; browser checks use `expect`. Backend 134
passed, frontend 64 passed. Pages: [decisions](decisions.md), [architecture](architecture.md).

## [2026-11-27] plan | Second merge of upstream/dev into the advisor branch
Pull request #5 (draft, to upstream `dev`) became conflicting because upstream moved from `39134d8` to `ac28aff`
on 2026-11-26. `git fetch upstream` (owner's go) and read-only `gh` queries (owner's go): the new commits came from
pull requests #9 (plan export specification), #8 (studio branding preview) and #14 (3D walkthrough), plus direct
commits to `dev` (a CI workflow, a test-collection fix, wiki text). No new migration, no change to `uv.lock`, no
change to `backend/app`. Pull requests #4 and #10 (Hebrew RTL) were still open, so the RTL check of the advisor
page was not due. The installed git (2.34) lacks `merge-tree --write-tree`, so the legacy read-only form predicted
the conflicts: 7 files. Decisions: merge, never rebase, no force-push, nothing pushed before the owner's go.
Pages: [decisions](decisions.md), [open-items](open-items.md).

## [2026-11-27] build | Merge of upstream/dev (`ac28aff`), seven conflicts resolved
Merge commit `27cdc3f`, `git merge --no-ff`. The seven conflicts were exactly the predicted ones: the browser-test
fixture `backend/tests/test_e2e.py` (our teardown, which waits and then kills, kept; it covers upstream's wait) and
six wiki pages (both sides kept; our reworded "later-phase widgets" decision kept, since upstream's copy was the
unchanged base line; one combined "Not built yet" list; upstream's own 2026-11-26 test figures kept and labelled as
upstream's). Code that merged cleanly: the editor's walkthrough button, overlay and key guard next to our advisor
tab. Diff of the merge against our branch: 28 files, 1374 insertions, 16 deletions. Pages:
[overview](overview.md), [testing](testing.md), [security](security.md), [decisions](decisions.md),
[open-items](open-items.md).

## [2026-11-27] test | Baseline and after the merge
Baseline on `7bc6c99`: backend `222 passed` as is; with `ALLOWED_ORIGINS` set `2 failed, 220 passed` once (one of
them `test_e2e.py::test_designer_opens_studio_invites_and_revises_client_plan`; the other name was not kept) then
`222 passed` twice; both browser files `20 passed`; frontend `50 passed`. After the merge: backend `222 passed` as
is and with the variable; browser files `20 passed`; frontend `76 passed`; a clean worktree with no `.env` and no
`config.js` (as the pull-request job): backend `99 passed, 123 skipped` (every skip is the missing-Supabase marker),
frontend `76 passed`. The header-overflow test passed and a throwaway measurement gave the same numbers as before
(designer 81 px at 768; client 170 px at 768 and 38 px at 900). Open item: the intermittent baseline failure.
Pages: [testing](testing.md), [open-items](open-items.md).

## [2026-11-27] lint | Code review of the merge resolution
One read-only `general-purpose` review (Sonnet), resumed once because the first report stopped early. No finding at
medium or high; four low: the pull-request CI row in `testing.md` quoted upstream's pre-advisor numbers (fixed),
no "Last result" or log entry for the merged tree yet (fixed by this commit), the Phase 1 line "Secrets only in
git-ignored files" in `security.md` (upstream's, present before the merge: not changed, recorded in open items), and
header-overflow figures that might have moved (measured: unchanged). Pages: [testing](testing.md),
[open-items](open-items.md).

## [2026-11-27] security | `security-review` of the merge resolution: no finding
The skill's own diff is against `origin/main`, which would hold all of upstream's code, so its analysis ran on saved
diffs of the resolution and the cleanly merged code. No finding at confidence 8 or above, so there was nothing to
filter. A short static pass (about 20 seconds, five tool calls). No `.env` file was opened. Pages:
[security](security.md).

## [2026-11-26] build | Invite links are emailed to the client
Creating an invite emails the personal link through the Resend HTTP API (`backend/app/mailer.py`), on the
existing httpx client. Off unless `RESEND_API_KEY`, `EMAIL_FROM` and `APP_URL` are set; the link is built from
`APP_URL`, never from the request. At most 20 emails per studio a day. A failed send never fails the invite: the
dashboard copies the link instead. Commit `4ce5db5`. Pages: [architecture](architecture.md), [security](security.md).

## [2026-11-26] design | Invite email as an invitation card
Branded HTML email (`backend/app/invite_email.html`): hero photo with the logo mark baked in
(`frontend/img/email-hero.jpg`, from `interior-concept.jpg` and the new `logo-mark.svg`), tagline "Your space,
your style. Let's design it together.", three steps, full-width button. Tables and inline styles only, for Gmail
and Outlook. Checked at 680 and 375 px with very long names. Commits `5bd9b63`, `3447205`, `72d9c61`.

## [2026-11-26] decision | Who may enter through an invite
The user decided: only the invited client, proven by a confirmed email address; client projects need an accepted
invite; invites expire after 14 days; a resend carries the same link; designers can cancel a pending invite.
Pages: [decisions](decisions.md).

## [2026-11-26] build | Invite identity, expiry, resend and cancel
Migration `20261126100000_invite_lifecycle.sql`; `accept_invite` checks the confirmed address from Supabase Auth;
`create_project` requires an accepted invite or membership; new resend and cancel endpoints; one open invite per
address; 60 s double-send guard; dashboard buttons. Commit `41da67a`. Pages: [architecture](architecture.md),
[security](security.md), [open-items](open-items.md), [overview](overview.md).

## [2026-11-26] security | Review of the invite email and invite access changes
`security-review` on the branch, then a focused pass over every access decision of commit `41da67a`. No critical
or high finding. Recorded: email confirmation is off on the dev settings, so the identity check is only real once
it is on; invite email text comes from user-controlled names. Pages: [security](security.md),
[open-items](open-items.md).

## [2026-11-26] test | Invites verified on a fresh test project
New Supabase project for tests (all 7 migrations applied). Backend 122 passed (9 browser journeys included),
frontend 33 passed. New: `backend/tests/test_invites.py` (11), `test_invite_email.py`. Pages: [testing](testing.md).

## [2026-11-26] decision | Invite history lives in the Clients & invites panel
Invites belong to a studio, not a project, and a project card exists only after the client accepted. The user
chose: full history and the address correction in the dashboard's "Clients & invites" panel; each project card
shows a read-only line naming the invite that brought its client in. Pages: [decisions](decisions.md).

## [2026-11-26] build | Invite history and correct-address-and-resend
Migration `20261126110000_invite_delivery_and_correction.sql` (send status per invite, `replaced_by`, function
`correct_invite` in one transaction). `POST .../invites/{id}/correct`; every send recorded and claimed first so a
double click or parallel request sends once; history includes cancelled and replaced invites; `EMAIL_REDIRECT_TO`
for dev. The history is a list, not a table: the panel is a narrow column at every width and a table cut its
buttons off (seen on screenshots at 1280 and 390 px). Commit `a592b7f`. Pages: [architecture](architecture.md),
[security](security.md), [open-items](open-items.md).

## [2026-11-26] security | Review of invite history and correction
No critical or high finding. `correct_invite` is `security definer`; a test proves anonymous and signed-in callers
cannot run it through the Data API (commit `6e59891`). Pages: [security](security.md).

## [2026-11-26] docs | PR overview for the reviewer
`docs/pr-overview.html`: a self-contained Hebrew (RTL) page that explains every change in the PR, how to see and
test it, the real test results and what still needs checking. Sample data only.

## [2026-11-26] test | History and correction verified
Backend 131 passed (9 browser journeys included), frontend 37 passed, on the dev test project. Pages:
[testing](testing.md).

## [2026-11-26] build | Product catalog MVP
Catalog page, mock data, shopping list, export and approval. Frontend 42 passed, geometry 22 passed, two
stubbed browser journeys passed; integration and real E2E suites not run (no `backend/.env`). Security
review inline: no high or medium findings. Commits 3233bda, 6806410, 6348a01, 6d76bbb. Updated overview,
architecture, testing, design, decisions, open-items.

## [2026-11-26] build | Plan export (contributor's pull request)
Server-side export of a saved plan version to PDF, PNG and DXF, the export dialog in the editor and the
`plan.exported` activity event, tests first. Commits `03f552e`, `ee34403`, `efe6f1a`, `f0ff0ff`, `f0ed5e5`,
`a9f63b2`. Pages: [architecture](architecture.md), [overview](overview.md), [decisions](decisions.md).

## [2026-11-26] security | Review of plan export
Security-reviewer agent, Python code review, `security-review` on the commits. Fixed: PDFium thread safety, one
export per user, door swings and diagonal walls off the page, Hebrew ellipsis. `security-review`: no finding.
Commits `2a122d3`, `eb91b9a`. Pages: [security](security.md), [open-items](open-items.md).

## [2026-11-26] test | Plan export verified
Backend 183 passed, frontend 36 passed, locally on top of `dev` at `e53276a`. One known flaky browser test from
Phase 2 fails about half the runs, also without these changes. DXF not opened in a CAD program. Pages:
[testing](testing.md).

## [2026-11-26] plan | How we move: walking paths from a short video
The user brought the idea (one person, fixed camera, one path, client notes). Plan approved: detection in the
browser, path drawn over a still frame, notes on the path. The user first chose COCO-SSD over YOLOv8 because of
the AGPL licence, then asked for YOLOv8. Pages: [walk-paths](walk-paths.md), [decisions](decisions.md).

## [2026-11-26] build | How we move
Migration `20261126130000_walk_paths.sql` (applied to the dev project with the user's approval),
`backend/app/routes/walk.py`, `frontend/walk.html`, YOLOv8n (ONNX) with onnxruntime-web in the browser. Commits
`00d4342`, `8db867c`, `4306f3c`, `878fb02`. Pages: [walk-paths](walk-paths.md), [architecture](architecture.md),
[overview](overview.md), [open-items](open-items.md), [index](index.md).

## [2026-11-26] test | How we move
Frontend 71 passed, walking-path API 34 passed, browser 3 passed (real YOLOv8 in one), full backend 133 passed and
1 failed on a Supabase timeout that passed when run again. Pages: [testing](testing.md).

## [2026-11-26] security | How we move
`security-review`: no finding. Pages: [security](security.md).

## [2026-11-26] docs | How we move sent as pull request #29
From the fork branch `feat/walk-paths` to `dev`, with screenshots from `design/walk/`. Not merged.


## [2026-11-26] plan | Room scan with YOLOv8
Approved plan: YOLOv8n as ONNX in the backend, a structured `room_items` list, the person confirms each
detection, branch `feature/room-scan` from `dev`. Pages: [decisions](decisions.md).

## [2026-11-26] build | Room scan and the "In the room" tab
Model (`06dc9c0`), vision module (`5904d03`), table (`36b56fc`), API (`46e8ff9`), logic (`c4a6d33`), review fixes
(`a802b21`), tab (`566d503`), browser journeys (`1cd40e4`). Pages: [architecture](architecture.md),
[overview](overview.md), [open-items](open-items.md).

## [2026-11-26] security | Review of the room scan
Database and code reviews, findings fixed; `security-review`: no High or Medium finding. Pages:
[security](security.md).

## [2026-11-26] test | Room scan, partly verified
`test_vision.py` 35 passed, frontend 40 passed. Integration and browser tests not run: empty Supabase keys in
`backend/.env` and the migration not applied. Pages: [testing](testing.md).

## [2026-11-26] decision | Inspiration images: YOLOv8 plus colours
User's choice, built after the room scan. Pages: [decisions](decisions.md), [open-items](open-items.md).

## [2026-11-26] docs | Room scan sent as pull request #30
Upstream `dev` merged into `feature/room-scan` (wiki conflicts kept both sides; `test_room_items.py` no longer
imports `app.main` at module level, so collection works without secrets). Without secrets: backend 57 passed,
123 skipped; frontend 66 passed. Pull request #30 to `dev` of the upstream repository, noting the overlap with
pull request #28 (a spec that prefers RF-DETR for licence reasons) and the tests not yet run.

## [2026-11-26] plan | Inspiration analysis and style profile
Approved plan: YOLOv8 objects plus a colour palette per inspiration image, a style profile on the Moodboard tab,
branch `feature/inspiration-analysis` on top of `feature/room-scan`.

## [2026-11-26] build | Inspiration analysis and the "Style profile" card
Commits in `git log feature/room-scan..feature/inspiration-analysis`: table
`asset_analyses`, analysis on upload and on demand, `GET /style-profile`, the card and "Add colours to the brief",
consultant context. Pages: [architecture](architecture.md), [overview](overview.md), [decisions](decisions.md),
[open-items](open-items.md).

## [2026-11-26] security | Review of the inspiration analysis
Database and code reviews, findings fixed; `security-review`: no High or Medium finding. Pages:
[security](security.md).

## [2026-11-26] test | Inspiration analysis, partly verified
Unit 47 passed, frontend 93 passed, CI-like run 69 passed / 138 skipped. Integration and browser tests not run
(empty keys, migrations not applied). Pages: [testing](testing.md).

## [2026-11-26] docs | Inspiration analysis sent as pull request #32
Pull request #32 to `dev` of the upstream repository, stacked on #30 (merge #30 first, then apply both migrations).
## [2026-11-26] build | Item detection (contributor's branch)
Model RF-DETR Small int8 through ONNX Runtime; `owned_items`, the `models` bucket and `append_existing_items`;
detect and owned-items endpoints; detection dialog and "My items" on the brief page; "My items" in the editor palette;
publish script for the model. Supabase's 50 MB file limit led to the int8 model (39 MB). Pages:
[architecture](architecture.md), [decisions](decisions.md), [overview](overview.md).

## [2026-11-26] security | Review of item detection
Security, database and code reviews by agents; fixes for the model load, the brief overwrite, service-role updates,
the isolation test, stale dialog answers and error messages. Pages: [security](security.md), [open-items](open-items.md).

## [2026-11-26] test | Item detection verified
Backend 163 passed, frontend 61 passed, locally with the real model. Pages: [testing](testing.md).

## [2026-11-26] build | Realtime consultant, phase 1
Contextual streaming chat: sessions migration, context builder, prompt module, SSE endpoint, editor side panel,
safe markdown. Commits `339edaa`, `0779e50`, `914c56d`, `2919f37`, `0728349`, `d980326`, `ea3b9eb` on
`realtime-consultant`. Pages: [architecture](architecture.md), [decisions](decisions.md), [testing](testing.md).

## [2026-11-26] test | Realtime consultant verified (without Supabase)
Runnable backend suites 102 passed, panel browser journeys 14 passed, frontend 60 passed. Supabase-backed suites could not run (no `backend/.env`).

## [2026-11-26] security | Realtime consultant review
No finding at confidence 8 or above; see [security](security.md).


## [2026-11-26] build | Accessibility: tests, fixes and Hebrew statement
Branch `accessibility`. axe-core tests first (18b4bd0), then skip links, labels, contrast, reduced motion (a8060e1),
`test_consultant.py` skips without Supabase (05518df), Hebrew statement page. test_a11y 40 passed, frontend 31 passed,
backend 49 passed / 64 skipped (no Supabase config). Pages: [accessibility](accessibility.md), [open-items](open-items.md), [testing](testing.md).

## [2026-11-26] build | Accessibility: responsive navigation
Section links on the studio dashboard below 1200 px; workspace tabs row and Sign in/out button on phones; axe on phone viewport. Backend 70 passed / 64 skipped (no Supabase config), frontend 31 passed. Pages: [accessibility](accessibility.md), [open-items](open-items.md).

## [2026-11-26] build | Accessibility options widget
Floating button with display options on every page, `forced-colors` support. Caught and fixed a bug where Reset left classes behind. backend 103 passed / 64 skipped (no Supabase config), frontend 31 passed. Pages: [accessibility](accessibility.md), [testing](testing.md).

The entries below also come with pull request #24 (contributor's fork), after it caught up with `dev`.

## [2026-11-26] build | Mobile web branch merged with dev
`dev` merged into `mobile-web` (`e5ae64b`). Conflicts in `app.css` and four wiki pages, resolved by keeping both
sides. On the merged tree: backend 123 passed, frontend 67 passed, walkthrough tests included. Pages: [log](log.md).

## [2026-11-26] build | 3D walkthrough on phones, review answers
The phone CSS hid the context-bar group that holds the merged walkthrough's button. It now shows icon-only, and the
3D view takes the whole stage (`2f8c0fb`). From the user's review of the screenshots: the inspector sheet reopens for
each newly selected item, and the studio chip hides below 360 px. A code review then found that the phone catalog
painted over the 3D view and its pad, and that the sheet could reopen beside the open catalog. Both fixed in `81e0726`,
together with safe-area padding that was counted twice and the chip rule, now limited to pages with the drawer.
Pages: [design](design.md), [decisions](decisions.md).

## [2026-11-26] test | Merged mobile branch verified
Backend 131 passed (31 in `test_e2e_mobile.py`), frontend 67 passed. Two full runs were broken partway by another
session's test run on the same Supabase project, whose teardown deleted this run's accounts; rerun when that session
was idle. A visual check found the 2D zoom buttons painted over the phone 3D view and the area wrapping at 320 px, both
fixed in `2148048`. `security-review` on `e5ae64b`, `2f8c0fb`, `81e0726` and `2148048`: no findings. Pages:
[testing](testing.md), [open-items](open-items.md).

## [2026-11-26] docs | Pull request #24 presented with screenshots and a video
At the contributor's request the pull request description now shows a banner, a screenshot grid and a video tour.
Phone clips were recorded with Playwright from this branch (demo project, `example.com` demo accounts, nothing saved)
and composed with Remotion 4.0.542 into a 41 s MP4 and a 32 s GIF teaser. The media and the Remotion source live on
a separate orphan branch, `pr-24-media`, in the contributor's fork; nothing of it is in this branch's diff. Remotion's
licence is free for individuals and small companies; a company of more than three people needs a paid licence to use it.
Pages: [log](log.md).


## [2026-11-26] build | Phase 3 budget and shopping list (code written, not yet verified against Supabase)
Table `budget_items` (migration `20261126090000_phase3_budget.sql`, not applied yet), routes `GET/PUT /v1/projects/{id}/budget`
and `GET .../budget/suggestions` (`backend/app/routes/budget.py`), page `frontend/budget.html`. Default prices are
placeholders in `backend/app/catalog.py`. Passing: schema unit tests (`test_budget_schema.py`), frontend 41 of 41.
Written but never run (no Supabase project): `backend/tests/test_budget.py`. Not written: browser E2E for the budget page.
Security review not run yet. Pages: [architecture](architecture.md), [testing](testing.md), [open-items](open-items.md).

## [2026-11-26] build | Budget page: unsaved-changes notice, invalid-field marking, CSV export, focus after remove
Branch `budget-calculation` (from `dev`), nothing pushed. Frontend 43 of 43 passing. Download CSV has a BOM and a guard against
spreadsheet formulas; it and Print use the last saved budget. Not checked in a browser. Still blocked on a Supabase project:
migration, integration tests, browser E2E and security review. Decided with the user: no new Supabase project, no push for now.

## [2026-11-26] docs | Budget branch made merge-ready for the main Supabase project
The branch holds no keys, no `.env`, no `config.js` and no demo files. After a merge the main project connects through its
own `backend/.env` and `frontend/js/config.js`; only the migration `20261126090000_phase3_budget.sql` has to be applied
(`supabase db push`, before starting the new backend). Steps added to the README. Nothing was applied or pushed.

## [2026-11-26] build | Budget and shopping list
Ported to this branch from a contributor's fork, in English: estimates schema (atomic replace, read-only RLS),
API with a synthetic sample list, `budget.html` with CSV import and export, links from the project list, editor,
brief and consultant pages. The new editor tab widened the page near 900 px, so the header tabs now scroll between
768 and 1199 px. Commits `d804409`, `278d4df`, `1101993`. Pages: [overview](overview.md), [architecture](architecture.md),
[open-items](open-items.md).

## [2026-11-26] test | Budget and shopping list verified
Locally: backend 237 passed, 0 failed, 0 skipped (before this change: 100 passed), frontend 92 passed (before: 57). The migration was already applied to the database used. No
security review or code review at this point (see the next entry). Pages: [testing](testing.md), [open-items](open-items.md).

## [2026-11-26] security | Budget and shopping list: security review and CSV fix
Security review done: one Medium finding, CSV formula injection (a value such as `x;=1+1;y` was exported raw, and a
spreadsheet with a `;` list separator would split it into a formula). Fixed in `de9a23c`: formula characters after
a `;`, tab or line break are defused, values with `;` or tab are quoted, and the import reverses it. No other
finding. The code was code-reviewed in its source form before porting (a 500 on a huge quantity, fixed); there was
no separate review of the ported diff. Frontend 97 passed, 0 failed; backend and E2E tests were not rerun for this
fix. Pages: [open-items](open-items.md).
