# URGENT_CHANGES.md

Systematic review findings for CampusLoop (`E:\AI-Stuff\Opencode\AP_mini_project\Project`).
Scope: static code review of app Python, HTML pages, CSS, seed/check scripts, docs, and repo artifacts. `check_flow.py` / seed / py_compile were **not executed** because they mutate workspace files (`campusloop.db`, `__pycache__`).

## P0 — Security / data integrity (fix first)

1. **Stored XSS via listing availability dates (unescaped output).**
   - Evidence: `app/listings/service.py:76-77` stores `available_from`/`available_to` raw; `app/listings/routes.py:77-78` renders them via `format_datetime()` without escaping; `app/listings/cards.py:22-26` only replaces `T` (no escape); `app/web/pages/listing_detail.html:26` displays them.
   - Risk: crafted POST to `/listings/create` can persist and render script/markup.
   - Fix: validate datetime format server-side (`YYYY-MM-DDTHH:MM`) before storing; escape/normalize on output (or return escaped formatted value); reject invalid values in `check_listing_form()`.

2. **Template/token injection through `render()` double substitution.**
   - Evidence: `app/web/render.py:28-29` does sequential `str.replace` over token values in insertion order; `html.escape()` does not escape `{`/`}`. `listings/routes.py:52` passes `search_text` before `listing_cards`; `listings/routes.py:66-79` passes `listing_title` before `interest_section`.
   - Risk: user-controlled values containing `{{...}}` can be re-expanded into HTML/tokens (e.g. search value `{{listing_cards}}`, title `{{interest_section}}`).
   - Fix: make rendering single-pass/safe (replace only known placeholders, do not re-scan inserted values), or escape `{`/`}` for text tokens and keep HTML tokens isolated.

3. **Cross-college IDOR on listing detail/interest.**
   - Evidence: `app/listings/repository.py:20-29` (`get_listing_by_id`) fetches by id only (no college filter), unlike `get_listings_for_college()` (`:8-17`). `app/listings/routes.py:59-80` serves detail to any signed-in user; `app/transactions/service.py:15-55` allows interest based on listing state only.
   - Risk: any signed-in user can view/act on another college's listing by ID.
   - Fix: require college ownership/scope check (pass current user college to lookup/service and deny when mismatch/not found).

4. **Profile picker can sign in as any existing user ID (cross-college).**
   - Evidence: `app/auth/routes.py:33-41` validates only digit + `get_user_by_id()` exists; `app/users/repository.py:18-25` has no college filter. Picker list is demo-college only (`app/auth/service.py:35-36`) but POST is not.
   - Risk: user can assume another college/user account by posting arbitrary ID.
   - Fix: only allow IDs returned for current picker scope (`DEMO_COLLEGE_ID`) or verify `user['college_id'] == DEMO_COLLEGE_ID`.

5. **Hardcoded secret key / weak session posture.**
   - Evidence: `app/config.py:9` sets `SECRET_KEY = 'campusloop-demo-secret'`; `app/__init__.py:10` uses it.
   - Risk: known secret allows session forgery in any non-local/demo deployment.
   - Fix: load secret from environment/config outside source control; keep a clearly marked dev-only fallback.

6. **No CSRF protection on state-changing POST routes.**
   - Evidence: POST forms/actions have no CSRF token: `app/web/pages/header.html:7` (logout), `app/web/pages/profile_picker.html` buttons generated in `app/auth/routes.py:23-26`, `login.html`, `signup.html`, `listing_form.html:15`, `interest_form.html:1`, transaction action forms in `app/transactions/cards.py:11,22`.
   - Risk: cross-site request forgery for logout/profile switch/listing creation/interest/confirm actions.
   - Fix: add CSRF token mechanism (or framework-supported protection) and validate on POST.

## P1 — Correctness / runtime crashes

7. **Malformed rent datetimes cause 500 in interest flow.**
   - Evidence: `app/transactions/service.py:44-45` calls `datetime.strptime()` on raw form values after only string presence/order checks.
   - Risk: bad input crashes request (`ValueError`), no `try/except` allowed by project rules.
   - Fix: add explicit `YYYY-MM-DDTHH:%M` shape/parse validation before `strptime`.

8. **Create-listing 500 on cross-mode non-numeric fields.**
   - Evidence: `app/listings/service.py:47-50` validates `price` only for sell/both and `rent_per_day` only for rent/both, but `:64-72` parses any non-empty `price`/`rent_per_day` with `int()`.
   - Risk: `mode=rent&price=abc` or `mode=sell&rent_per_day=abc` passes validation then crashes.
   - Fix: validate/parse only relevant fields for the selected mode; reject non-digit values for any provided numeric field.

9. **Numeric parsing edge cases (`isdigit` vs `int`, huge values).**
   - Evidence: `app/listings/service.py:47-50,58-59,65-72` uses `isdigit()` + `int()`; IDs from routes are accepted as Python ints and passed to SQLite.
   - Risk: non-ASCII digits can behave unexpectedly; very large integers can raise SQLite `OverflowError`.
   - Fix: enforce strict ASCII digit checks and reasonable bounds (`0 <= value <= max`), validate ID ranges.

10. **Race conditions / non-atomic transaction state changes.**
    - Evidence: `app/transactions/service.py:15-55` checks availability then inserts record then reserves listing (separate operations). `:78-98` writes confirmation, re-reads, then completes. No DB transaction/locking. `app/db.py:69-72` opens plain connections.
    - Risk: double booking, duplicate actions, inconsistent record/listing status under concurrent requests.
    - Fix: wrap critical flows in DB transactions; enforce status preconditions in SQL updates (`WHERE status = ...`); check affected row counts.

11. **Foreign keys declared but not enforced.**
    - Evidence: `app/db.py:10-66` declares FKs; `get_connection()` (`:69-72`) never executes `PRAGMA foreign_keys = ON`.
    - Risk: orphaned/invalid references silently allowed.
    - Fix: enable FK pragma per connection; add integrity checks where needed.

12. **Rent pricing calculation is misleading.**
    - Evidence: `app/transactions/service.py:46-49` uses `(end_time - start_time).days`, clamps `<1` day to 1.
    - Risk: 25 hours bills as 1 day; partial multi-day rentals are undercharged.
    - Fix: define pricing rule explicitly (ceil by 24h, or hourly/day granularity) and implement consistently; show rule in UI.

13. **Unknown `AUTH_PROVIDER` crashes app paths.**
    - Evidence: `app/auth/service.py:16-22` raises `ValueError('Unknown auth provider')`; no guarded fallback.
    - Risk: config typo causes 500 on auth-dependent requests.
    - Fix: fail fast at startup with clear config validation, or handle with safe default + explicit error page.

14. **DB connections not closed on exception paths / no busy timeout.**
    - Evidence: repositories (`app/users/repository.py`, `app/colleges/repository.py`, `app/listings/repository.py`, `app/transactions/repository.py`, `app/db.py`) close only on success path; no `busy_timeout`.
    - Risk: leaked connections/locks and `database is locked` 500s under concurrency.
    - Fix: use `try/finally` (or context-managed pattern compatible with project rules) and set busy timeout.

## P2 — Spec / contract drift (AGENTS.md mismatches)

15. **Off-spec routes/pages/features exist.**
    - Evidence: AGENTS route table does not include `/login`, `/signup`, `/logout`, but they exist in `app/auth/routes.py:44-71`; pages `app/web/pages/login.html`, `signup.html` exist.
    - Also `app/auth/password_auth.py:10` defines `PasswordAuth` (AGENTS allows only `AuthProvider` and `ProfilePickerAuth`).
    - Fix: either remove/disable off-spec password auth surface, or formally update AGENTS/spec/docs/ownership to include it.

16. **Route guard rule inconsistencies.**
    - Evidence: AGENTS requires every route except `/` and `/profiles` routes to start with `get_current_user()` + redirect. Off-spec auth routes lack guard; some listing routes redirect to `get_login_url()` instead of literal `/profiles` (`app/listings/routes.py:43`).
    - Fix: standardize guards/redirect target per agreed spec.

17. **Cross-feature table access by transactions repo.**
    - Evidence: `app/transactions/repository.py:7-47` joins `listings` and `users` directly.
    - Rule: AGENTS says feature must not touch another feature's tables.
    - Fix: fetch display data through owning feature service/repository functions; keep transactions repo focused on transaction_records.

18. **Undocumented cross-ownership function usage.**
    - Evidence: `app/auth/service.py:12-13` imports `get_user_by_email` and `insert_user` from `app/users/repository.py`; AGENTS lists only `get_all_users_for_college` and `get_user_by_id` as callable.
    - Fix: update contract (AGENTS) and ownership notes, or move signup/login persistence behind an agreed users service API.

19. **File/function size rule violations.**
    - Evidence: `app/listings/routes.py` (134 lines), `app/listings/cards.py` (100), `app/transactions/service.py` (98) exceed 80-line limit; `express_interest()` and several `register_routes()` blocks exceed 30-line function guidance.
    - Fix: split by responsibility (validation/helpers/builders) while preserving required names/signatures.

20. **Python file header rule violations.**
    - Evidence: all `app/*/__init__.py` files are empty (no 3-5 line header comment). Some modules have tight/missing spacing around header blocks.
    - Fix: add required headers or adjust rule consistently.

21. **Dead/unused contract surface.**
    - Evidence: `app/colleges/repository.py:get_college_by_id()` unused; `app/config.py:FEATURES` unused; `listings.image_url` never used.
    - Fix: remove dead code/columns from active scope or wire them intentionally; update docs.

## P3 — UX / HTML / CSS bugs

22. **Broken transaction CSS class names (visible styling bug).**
    - Evidence: `app/transactions/cards.py:11` `inlineform` (should be `inline-form`), `:13` `emptymessage` (`empty-message`), `:44` `recordheading` (`record-heading`).
    - Fix: use exact CSS class names from `app/static/css/forms.css`, `base.css`, `cards.css`.

23. **Header shows confusing logged-out state and invalid nesting.**
    - Evidence: `app/web/pages/header.html:7` always renders "Signed in as {{current_user_name}}" + logout form, even when not signed in; form is nested inside `<span>` (invalid structure). `app/web/render.py:21-25` sets fallback name to "Not signed in".
    - Fix: render auth-appropriate header state; move logout form to valid block container.

24. **Auth-mode CTA/link inconsistency.**
    - Evidence: `home.html:16` links to `/profiles`; many routes hardcode `/profiles` while `get_login_url()` exists (`app/auth/service.py:39-42`).
    - Fix: use one source of truth for login entrypoint based on `AUTH_PROVIDER`.

25. **Listing form UX/validation mismatches.**
    - Evidence: `listing_form.html` labels say rent dates/price needed for Rent/Sell but mode `both` also requires them (`service.py:53-56`); values are lost after redirect-on-error (`listings/routes.py:99-102`); no empty default select option.
    - Fix: align labels with rules, preserve submitted values on error, add explicit placeholders.

26. **Detail page noisy/misleading fields.**
    - Evidence: `listing_detail.html:22` always shows deposit (`₹0` for no-deposit sales); `:26` always shows availability (`- to -` for sales). `listing_status` rendered raw.
    - Fix: conditionally render deposit/availability by mode/data; format status for display.

27. **Accessibility/responsive basics missing.**
    - Evidence: no `<meta name="viewport">` on pages; discover search input lacks label (`discover.html:15`); no `:focus-visible` styles in CSS.
    - Fix: add viewport/meta, labels/aria, keyboard focus styles.

28. **Discover includes unavailable listings.**
    - Evidence: `app/listings/repository.py:12` orders by status but does not filter to `available`.
    - Risk: reserved/completed items appear as normal discover results.
    - Fix: filter by `available` for discover (or clearly separate sections with status-aware actions).

29. **Empty-state/edge-case UI gaps.**
    - Evidence: profile picker renders empty grid when no users (`app/auth/routes.py:21-27`); my-listings can show repeated "Nothing here yet" pattern by design.
    - Fix: add explicit "No profiles/listings/records" states.

## P4 — Docs / repo hygiene / tests

30. **Merge-conflict residue and stale docs.**
    - Evidence: `EXPLAIN.md:3` has `HEAD`, `:76` `=======`, `:190` `6b12d55 (B7)`. README/CODE_MAP/EXPLAIN omit real auth flow, demo creds, check script, and contain inaccurate caller/module claims.
    - Fix: clean EXPLAIN conflict markers; update README/CODE_MAP/EXPLAIN to match actual behavior/spec.

31. **Seed output mismatch (uncommitted).**
    - Evidence: `app/seed/run_seed.py` currently modified to print `Seeded: 3 colleges, 6 users, 6 listings`; actual seed inserts 5 users (`app/seed/users.py`). Working tree shows `M app/seed/run_seed.py`.
    - Fix: correct message (or seed data) and commit intentionally.

32. **`check_flow.py` has side effects and coverage gaps.**
    - Evidence: `check_flow.py:18` runs `run_seed()` at import time (DB-destructive). It tests password login/signup path, not the configured profile-picker path; misses XSS/date/IDOR/race cases.
    - Fix: move execution under `__main__`; add tests for configured auth mode and negative/security cases.

33. **Tracked/generated artifacts and leftovers.**
    - Evidence: `warmup.db` is tracked; `campusloop.db` and `__pycache__/` exist in workspace; `warmup/` leftover present.
    - Fix: remove tracked generated artifacts from git, keep ignores for `.db`/`__pycache__`, clean leftovers if out of scope.

34. **Local tooling edge cases.**
    - Evidence: `show_page.py` uses `sys.argv[1]` without arg check and can read arbitrary page_name path; may fail on Windows console encoding for `₹`/emoji output.
    - Fix: validate args/page name (`^[a-z_]+$`), print friendly usage, set UTF-8 output handling where needed.

## Second-pass addendum (confirmed, read-only)

- **Render behavior details:** `render()` does sequential global `str.replace` in passed-token order with no leftover-token check (`app/web/render.py:28-30`). Missing tokens remain in HTML; bad page names raise `FileNotFoundError` (500). Flash messages are consumed only when `{{error_message}}` is present in the template.
- **IDOR detail (confirmed):** `/profiles/choose` accepts any existing numeric user ID (no `DEMO_COLLEGE_ID` scope check). `get_listing_by_id()` is id-only (no college filter), so detail/interest can target another college's listing by ID.
- **Create-listing crash detail:** mode-specific validation misses cross-mode fields, but `create_listing()` still `int()`-parses any non-empty `price`/`rent_per_day` (`mode=rent&price=abc` / `mode=sell&rent_per_day=abc` => 500).
- **Discover mismatch:** SQL orders by status but does not filter unavailable listings (`app/listings/repository.py:12`), so reserved/completed items appear in Discover.
- **DB hygiene:** repositories close connections only on success paths; no busy timeout; FK pragma not enabled.
- **Repo/history observations:** `git status` shows `M app/seed/run_seed.py` and `?? URGENT_CHANGES.md`; `warmup.db` is tracked. Git history contains duplicate step IDs and cross-ownership config edits (A5b/C4 flipped `AUTH_PROVIDER`).
- **Safe static check:** grep found no `try/except`, `render_template`/Jinja, `<script>`, `javascript:`, `onerror=`, `onclick=` in `app/`.

## Code quality direction (requested)

- **Humanized, readable code:** prefer clear naming, straightforward control flow, and small focused functions where they improve understanding (not just to satisfy an arbitrary line-count target).
- **No unnecessary line-count limit:** do not split files/functions artificially only to meet a line limit; split only when it makes responsibility and maintenance clearer.
- **Every line must earn its place:** remove dead code, unused constants/imports/functions, redundant wrappers, and noisy/repeated logic; keep comments/docstrings only where they explain intent or non-obvious decisions.
- **Cleaner, standard placeholders:** use consistent, conventional placeholder/value patterns in forms, templates, and seed/demo data (clear labels, realistic example values, consistent date/price/status formatting).
- **Efficient but simple:** avoid wasteful repeated work (duplicate lookups/queries/renders), but keep solutions simple and explicit over clever abstractions.

## Suggested fix order (minimal risk)

1. Fix P0 security bugs (XSS, render token injection, IDOR/college checks, secret/CSRF plan).
2. Fix P1 runtime crashes/validation (datetime parsing, create_listing mode parsing, status/ID validation).
3. Make transaction/listing state updates atomic and enforce FK/status preconditions.
4. Fix visible UI/spec breaks (transaction class names, header/auth-mode consistency).
5. Refactor for clarity/efficiency (remove dead code, simplify flow, standardize placeholders) without artificial line-limit churn.
6. Reconcile spec/docs/tests and clean repo artifacts.

## Verification checklist after fixes

- `python -m app.seed.run_seed` prints correct seeded counts.
- `python check_flow.py` passes (and no longer mutates DB on import).
- Manual/automated checks:
  - cannot inject HTML via `available_from`/`available_to`/search/title;
  - cannot access another college listing by ID;
  - cannot sign in as out-of-scope user via forged `user_id`;
  - invalid rent datetime is rejected with flash, not 500;
  - `mode=rent` with bad `price` field does not 500;
  - duplicate interest/confirm requests do not corrupt state;
  - transaction record action buttons render with correct CSS classes.