# Security

Sources: `supabase/migrations/`, `backend/app/main.py`, `backend/tests/test_api.py`, commit `f4ed029`.

## Tenant isolation

- A studio member sees the studio's projects. A client sees only their own. Enforced by RLS policies.
- Proven by tests through the API and directly against the Supabase Data API: no reading another
  studio's data, no direct writes, nothing visible to an anonymous caller.

## Controls in place

- JWT checked on every protected route; anonymous sign-ins are rejected.
- Strict input schemas: unknown fields rejected, numbers bounded, ids unique, openings must fit their wall.
- Request bodies capped at 2 MB by counting received bytes, so chunked uploads are capped too.
- Per-account quotas on projects and versions.
- Suspended studios cannot be written to.
- Invite tokens are random; the public invite lookup never returns the email.
- supabase-js is served from `frontend/vendor/`; every page has `script-src 'self'`.
- The DOM builder writes text nodes only, so plan and project names cannot inject markup.
- Cutouts: the storage path always comes from the database row, never from the request. Reads go through
  the caller's RLS; writes use the service key only after that check. The daily cap is reserved before the
  model runs. Photos must be JPEG, PNG or WebP by their bytes, enforced in the upload route and again in the loader.
- Model files come from pinned URLs and must match a pinned SHA-256 before use. They are never committed.
- Test accounts carry a per-session tag, so a run deletes only its own accounts (and any older than six
  hours, left by a crashed run) ([testing.md](testing.md)).

Reviews of `moodboard-cutouts` (no finding at confidence 8 or higher, unless noted): the model fetch; the vision
module (one fix: the loader now accepts only the three formats); the detect and cutout endpoints; the dialog,
its browser journeys and the CI fetch step; the test teardown.
- Secrets only in git-ignored files. History was scanned before the repository was published.

## Review of Phase 1

Independent security review and code review. No critical or high security finding. Fixed: CDN script
without integrity, chunked-body bypass of the size cap, account flooding, a race allowing two owned
studios, writes to suspended studios, sequence grants.

Not fixed, by decision: see [open-items.md](open-items.md).

## Review of the client portal and studio dashboard

No finding. The studio activity endpoint answers 403 to anyone who is not a member of an active
studio with that id, whether or not the studio exists, and returns no actor ids, tokens or emails.
A client's plan is drawn as SVG in the designer's browser from values the backend schema bounds as
finite numbers and fixed literals.

## Review of the AI advisor

Four `security-review` runs on the local commits before any push:

- the backend (`baa3fa9`, `2490bec`): no finding;
- the page with `apiStream` (`e3d03d3`): no finding;
- the whole branch against `origin/dev`: no vulnerability. It raised five LOW candidates (designer-written
  room names in the client's prompt; a notice that understated what is sent; the new dependency set; log
  pins aimed at the wrong logger names; the key held as a plain string). Each went to its own
  false-positive check and none held (1 to 2 out of 10);
- the hardening commit `b259ea8`: no vulnerability; seven candidates, all non-findings.

Hardening applied anyway (`b259ea8`): the `httpx2` and `httpcore2` loggers pinned to WARNING next to
`openai` and `httpx` (the installed SDK sends requests through `httpx2`, so the old pin named the wrong
logger), the stale comment corrected, a system-prompt rule that room and project names are data and not
instructions, and a notice that lists everything sent to OpenAI.

Controls, all tested ([advisor.md](advisor.md)):

- Only the client who owns the project reaches Groq: 401, 404 (not visible), 403 (studio member or
  inactive studio) and 422 are answered before the stream opens, and Groq is not called for them.
  The "not configured" answer (503) comes after those checks.
- The system prompt is a constant; user text never enters it. It says that project and room names are
  data, not instructions. The model has no tools. This reduces prompt injection, including text a
  designer saved in a room name, but cannot rule it out.
- The project data sent to Groq is read with the caller's JWT and limited to the name, property type,
  room names and types, and counts.
- The provider's address is the constant `GROQ_BASE_URL`; no setting or user input can point the API key
  at another host. A test checks the URL, the key header and the request body that the real SDK sends.
- Groq's 429 is answered with a fixed message under the code `rate_limited`; a test seeds the provider's
  error body with a marker and checks that it appears in no event and no log (only the exception type name
  is logged).
- No question, history or reply text in logs or audit rows; provider error text is never returned. The
  `openai`, `httpx`, `httpx2` and `httpcore2` loggers are pinned to WARNING. A test runs the real SDK over
  a canned network with every logger at DEBUG and fails if any logger outside `app.*` speaks; a control
  test shows it does fail when a pin is lifted. The `httpcore2` pin is checked by level only, because the
  canned network never reaches it.
- The page builds the reply with a text node and `textContent`; the bearer token only goes to the
  configured API host, and the project id is encoded into the request path.
- Audit rows `advisor.asked` have no studio, so members never read them.

Known limits are in [open-items.md](open-items.md): the one-reply lock is per process, project data goes
to a third party (Groq), and the daily quota overlaps another team's cost budget. The notice names what
is sent, but whether that is enough consent is still undecided. Groq's free-tier limit is shared by all
users, so one user can make the advisor answer "busy" to the others (availability, not a data exposure).

Looked at and left alone, because they are not vulnerabilities today: the Groq key is a plain string in
`Settings` like the Supabase keys (nothing logs or returns the settings); `hpack` and `h2` would log
headers at DEBUG only if HTTP/2 were switched on for the SDK client, which it is not.

Process note: in the second review the sub-task was told to use read-only file tools and also ran two
read-only shell commands. Nothing was changed.

### Switch from OpenAI to Groq (2026-11-25)

Both reviews covered `git diff dev...HEAD` only (the owner's choice). The `security-review` skill itself
diffs against `origin/main`, which also contains the earlier advisor work; its base cannot be changed, so
its analysis was run on a saved copy of the `dev...HEAD` diff instead.

- A `general-purpose` reviewer with a security brief (read-only, no `.env`): no vulnerability, nothing at
  or above low. It examined and rejected: the log of a `RateLimitError`, an information difference between
  `rate_limited` and `upstream` (both come after the access checks), the base URL being overridden (it is
  a constant passed explicitly), leftover `OPENAI_*` variables (the advisor does not read them, tested; after the upstream merge they belong to the consultant), a whitespace-only key,
  retry amplification (`max_retries=0`), the key's `repr`.
- The `security-review` skill (identification step, read-only file tools): no finding at the 8-of-10
  bar, so no false-positive checks were needed. It did not re-read `frontend/js/pages/advisor.js`; the first
  reviewer did, and found the error text goes in as a text node.
- What the change adds: Groq's shared free-tier limit lets any user make the advisor answer "busy" to
  the others (availability only; the daily 50 and the one-open-reply lock still apply per user).

Reasoning guard for gpt-oss models (`git diff e0b4063..HEAD`, one `general-purpose` reviewer, read-only, told
never to touch any `.env` file; it reports it did not): no vulnerability. Checked and rejected: reasoning
text reaching events or logs (only `delta.content` is read; a test with a marker at DEBUG), user input
reaching the extra request parameters (they come from a constant and the trusted model ID), a bypass of the
per-user quota or lock by the larger token budget (bounded: 50 questions of up to 4000 tokens a day, up
from 1000 each), a look-alike model ID matching the prefix (the model ID is a trusted setting). It was
unsure about two things, neither a vulnerability: reasoning text placed inside `content` (for example in
think tags) would be shown to the user, and whether Groq counts the requested maximum against the shared
per-minute limit (an open item).

## Review of Phase 2 (backend)

`security-review` and a security-reviewer agent on the local commits. Fixed: a suspended studio could still
write design data; parallel uploads could pass the 30-image limit (now a database trigger); the consultant's
daily cap could be bypassed (empty answers, parallel calls, many projects) and is now reserved atomically per
user before the paid call; project text sent to OpenAI could pose as instructions (now an escaped,
untrusted input item). Checked, no finding: tenant isolation of every new table and route, upload byte
checks, signed URLs, no IDOR through asset or room ids. Not fixed: see the Phase 2 gaps in
[open-items.md](open-items.md). The Phase 2 frontend had a code review (fixed: expiring image links,
duplicate chat message after a failed answer, unvalidated `?project=`); a security review of the frontend
commits found nothing exploitable (text only through text nodes, image links http(s) only and generated by the
API, `?project` checked as a UUID, no inline scripts). Hardening noted in [open-items.md](open-items.md).

## Review of client tasks

`security-review` on the branch `client-tasks`: no finding at confidence 8 or above. Checked: only studio members
create and delete, only the project's client completes; a task is always looked up within the RLS-visible
project and every service-role write filters on that project id; strict schemas (no mass assignment); the update
guard trigger stops a task moving between projects; responses leave out user ids; the inbox reads through the
caller's RLS; task text reaches the DOM as text only; PATCH added to CORS with bearer-token auth (no CSRF).
A database review before applying the migration added the guard trigger, status consistency checks, a matching
index and a lighter lock in the quota trigger.

## Merge of upstream/dev (2026-11-26)

The streaming Groq advisor now lives next to upstream's saved-chat OpenAI consultant ([advisor.md](advisor.md)).

- **Database review** of upstream's four Phase 2 migrations (one reviewer, read-only, before they were applied as
  written): no critical or high finding; the two medium and six low findings are in [open-items.md](open-items.md).
  RLS on all new tables with SELECT-only policies, tenant isolation inherited from `projects`, `ai_conversations`
  own-only, definer functions with a pinned `search_path` and service-role-only, a private bucket, nothing destructive.
- **Code reviews** (four runs): the real defects were naming and documentation after the merge, test weaknesses and
  an editor header overflow; all fixed or accepted by the owner ([log.md](log.md)).
- **Security review** of the merge resolution and follow-ups, by a reviewer and by the `security-review` skill's
  analysis: no vulnerability. Checked: each client carries only its own key to its own host (the advisor passes the
  Groq URL explicitly, and the installed SDK falls back to `OPENAI_BASE_URL` only when no URL is given; a test pins
  each client's key and host); the advisor's access checks and their order are unchanged and run before the stream
  opens; the advisor's audit row still has no studio, so members cannot read it; CORS origins unchanged (upstream
  added PUT and DELETE, which the POST-only advisor route does not use); the 6 MB body limit applies only to
  `POST .../assets`; no test fake is reachable from the app (`e2e_app.py` is only started as a test subprocess,
  and it also switches the consultant off).
- Not changed, recorded as open items: the OpenAI organisation, project and custom-header environment variables would
  also be sent to Groq by the advisor's client; the consultant's audit event carries the studio id.

## Second merge of upstream/dev (2026-11-27)

Merge `27cdc3f` brought in upstream's studio branding preview, 3D walkthrough, plan-export specification and CI
workflow; no new migration. Two reviews of the resolution (a code review and the `security-review` analysis, both
on saved diffs of the resolution, not on the whole of upstream's code): no vulnerability, nothing at medium or high.
The security analysis was a short, read-only static pass: the walkthrough receives the plan only as numbers and
writes none of it to the page as HTML; the editor page's content security policy is unchanged; the new CI file keeps
its secrets in a job that runs only on pushes to `dev` and `main`, and this branch's test change keeps the
secret-free pull-request job from importing the app at collection time. Not a substitute for upstream's own review
of its code ([walkthrough review below](#review-of-the-3d-walkthrough-pull-request-14)).

## Review of the mobile web version

`security-review` was run 3 times on branch `mobile-web`: on 9e90834, on 89e0e14..321fd81 and on 2992a42. All 3 found nothing.

Checked:
- The drawer copies links with `cloneNode` and names with `textContent`. Every copied `href` is a fixed page plus an `encodeURIComponent` project id, so no `javascript:` URL can appear. Its proxy buttons only call the original button's handler.
- No `innerHTML`, inline scripts or `on*` attributes were added, and `script-src 'self'` is unchanged.
- sessionStorage holds only a notice flag.

The phone limits on the editor (walls, openings, room moves) are about UX, not security: the backend still validates every saved plan.

## CI (GitHub Actions)

Source: `.github/workflows/ci.yml`. The plan and the file were each reviewed by a security-reviewer agent, and
`security-review` ran on the commits. No critical finding. Two high findings on the plan, both built in:

- Secrets live in the environment `ci`, limited to `dev` and `main`, not at repository level. A fork, another
  branch or an edited workflow cannot get them (tried: refused).
- CI uses its own Supabase secret key, not the one from `backend/.env`.

Also in place: pull requests run in jobs with no secrets and never with `pull_request_target`; secrets reach
single steps, not the job; actions pinned to commit hashes and uv to a version; no cache, no artifacts
(Playwright traces hold tokens and the repository is public); read-only token.

**Before merging a pull request from a fork, read its diff of `backend/tests/`, `uv.lock`, `pyproject.toml`,
`frontend/package.json` and `.github/`.** Its green check ran without secrets; after the merge, the push run
executes that code with the service key.

What remains: the CI key is still a service key on the dev project; logs are public and GitHub masks exact
secret strings only, so a failing test's traceback is visible to everyone. See [open-items.md](open-items.md).

## Review of the 3D walkthrough (pull request #14)

Reviewed again here before merging, by reading and by a security-reviewer agent: no critical or high finding.
Plan values reach only three.js geometry as numbers, the content security policy is unchanged, and three.js is
served locally. The three vendored files are byte for byte the published npm package `three@0.180.0` (SHA-256
compared at merge time). The guard against oversized plans counts wall cuts, not boxes: the largest plan the
server accepts still makes the viewer's own tab sluggish ([open-items.md](open-items.md)).

## Railway deployment

The plan was reviewed by a security-reviewer agent before anything was created: no critical finding, four
changes adopted. Secrets never pass through Claude (the owner types them; no variable listing, `railway run`
or `railway shell`; deploys from GitHub only); one Supabase secret key per environment and a dedicated OpenAI
key with a spend limit; pull-request environments off; the frontend image built from an allow-list. The files
were then reviewed by a code-reviewer agent (no critical or high) and the `security-review` skill ran on the
branch's commits: no finding.

The frontend service holds public values only. CORS on each backend allows exactly its own environment's
frontend origin; checked from outside on `dev`: a foreign origin and the production frontend are refused.
Nothing in the backend reads the client address or forwarded headers. Before merging a pull request from a
fork, read its changes to `frontend/Dockerfile`, `frontend/Caddyfile` and `frontend/.dockerignore` too: they
run in the deployment. What remains is in [open-items.md](open-items.md) under Deployment; the layout is in
[deployment.md](deployment.md).

## Review of the villa demo (contributor's fork)

A security-reviewer agent on the three code commits: no finding. The download script accepts one host, keeps
every file name inside the asset folder and writes only model, image and sky types; the page sets text only;
its policy allows one import map by hash. Not checked: the vendored addons beyond targeted searches. The policy
does not restrict where images and requests load from.

## Review of plan export

A security-reviewer agent, a Python code review and `security-review` on the commits of the export branch.
Fixed: PDFium called from two threads at once (it is not thread-safe; could crash the process), one account
could hold every export slot (now one export per user, `Retry-After` on 429), door swings and diagonal walls
could fall off the page, an ellipsis on the wrong side of a shortened Hebrew name. Checked, no finding:
project/version pairing and RLS, role label, activity metadata, `Content-Disposition` (ASCII file name only),
user text in PDF (drawn as text, never parsed) and DXF (only a fixed notice), frontend (text nodes, `blob:`
download). Not fixed: see "Plan export" in [open-items.md](open-items.md).

## Review of "How we move" (2026-11-26)

`security-review` on commits `00d4342..878fb02`: no finding. Checked: a path id from another project (404 before
any write), author role set by the server, RLS and grants (SELECT only), the quota trigger (`search_path = ''`,
no EXECUTE for users), storage paths built by the server under `<project>/walk/`, image type from the bytes,
note and label text set as text, no `storage_path` or user ids in responses. `walk.html` alone allows
`'wasm-unsafe-eval'` (WebAssembly for the detector). Below the bar: `author_id` and `created_by` are readable
through direct SELECT by members of the same project.
## Review of item detection (proposed)

Security-reviewer, database-reviewer and code-reviewer agents, and `security-review` on the commits. Fixed: the model
was hashed and then loaded again from disk (now built from the checked bytes, cache in a private folder written
through `mkstemp`); the brief was read and written whole, so a concurrent save could be lost (now
`append_existing_items`); service role could update accepted items (revoked); the isolation test could pass on an
empty table (now inserts its own row and checks owner, designer, strangers and every write). Checked, no finding:
asset/project and item/project pairing, the `models` bucket (no policies, so users cannot list or read it), error
messages, frontend text handling. Not fixed: see "Item detection" in [open-items.md](open-items.md).

## Every stage

Run the `security-review` skill on the branch's local commits before pushing (`CLAUDE.md`, step 7), and add
the outcome here and to [log.md](log.md).

## Version comparison (2026-11-26)

Reviewed on branch `feature/version-comparison`, no high-confidence findings. The endpoint reads both versions
with the caller's RLS client and the project filter; ids are typed UUIDs; nothing is written. All names and
labels reach the page as text.

## Review of invite emails and invite access (2026-11-26)

- Accepting an invite needs a signed-in account whose **confirmed** email, read from Supabase Auth, equals the
  invited address (case ignored). A refusal does not reveal the invited address. A forward cannot use up the
  link, because only the invited address can accept it.
- Revoked invites, and expired ones that were not accepted, answer 404 everywhere. Resend and cancel check
  studio membership and that the invite belongs to that studio.
- `create_project` needs an accepted invite to the studio, or membership.
- Email: names are HTML-escaped, the subject has no line breaks, the link host comes from `APP_URL`, failures
  log only the error type. 20 emails per studio a day; one email per invite per minute.
- Open: the identity check is only as strong as email confirmation, which is off in the dev settings
  ([open-items.md](open-items.md)).

## Review of invite history and correction (2026-11-26)

- Correction, resend, cancel and the history need membership of the studio the invite belongs to; another
  studio's invite answers 404 and a non-member 403.
- `public.correct_invite` is `security definer` and executable by `service_role` only; a test calls it as an
  anonymous user, the studio's designer and another user through the Data API, and all are refused.
- A send is claimed with a conditional update before Resend is called, so parallel requests send once.
- `EMAIL_REDIRECT_TO` sends every invite email to one inbox. It must stay empty in production, or that inbox
  receives every client's link ([open-items.md](open-items.md)).

## Review of the room scan (2026-11-26)

Database review of the migration (fixed: photo of another project linkable, item could move project,
TRUNCATE left to the service role, lock stronger than needed, loose box check, blank labels). Code review
(fixed: unbounded decode memory, phone MPO JPEGs refused, 500 on extreme aspect ratios and edge boxes, model run
for a project with no image slot left, slot wait holding worker threads, concurrent first model load, order
dependent tests). `security-review` on the branch's commits: no High or Medium finding. Checked: tenant isolation
of every route (RLS-scoped check, then service writes filtered by id and project), composite foreign key,
file signature plus format allow list before decoding, fixed model path with checksum, no `innerHTML` in the tab,
hex-only colours, http(s)-only image URLs, no `storage_path` in responses.

## Review of the inspiration analysis (2026-11-26)

Database review of `asset_analyses` (fixed: re-analysis kept the old date; array checks could error instead of
failing). Code review (fixed: an analysis failure after the image was stored returned 500, so a retry uploaded
the image twice; a missing stored file or an image deleted mid-analysis returned 500; a broken model file was
re-read on every request; re-analysis could be looped, now a 10 s cooldown). `security-review`: no High or Medium
finding. Checked: re-analysis only after an RLS-scoped lookup of the image by id and project; `storage_path` comes
from the database, never from the request; the composite foreign key and trigger stop an analysis pointing at
another project's or a non-inspiration image; the cooldown and profile queries run with the user's JWT; the new
UI uses no `innerHTML` and hex-validated colours only.

## Realtime consultant (2026-11-26)

`security-review` over the branch's seven commits: no finding at confidence 8 or above. Checked: session and
version reads go through the caller's RLS client and are filtered by project; the working plan is validated
data and grants nothing; context is escaped and kept out of the system prompt; replies are rendered from text
only (browser test with `<img onerror>`, `<script>` and `javascript:` links). Not run here for lack of a
Supabase configuration: `backend/tests/test_consultant_sessions.py` (RLS and tenant isolation of sessions).
Run it against a real project before merging.
