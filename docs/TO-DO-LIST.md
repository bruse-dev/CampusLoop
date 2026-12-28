# TO-DO-LIST.md

History and active work queue for CampusLoop. Issues 1-22 below are resolved history from the 2026-12-17/27 classroom-demo work. The active queue is "Active queue — deployable website on Render" near the end of this file.

## 1. Listing creation form does not adapt to Sell vs Rent

**RESOLVED 2026-12-17, REVISED 2026-12-17:** `/listings/new` uses the restored form with the `I want to` mode dropdown; a small page script shows only the fields for the chosen mode. This section is kept as a history note.

**Where:** listing creation form (`app/web/pages/listing_form.html`), used by `GET /listings/new` and `POST /listings/create`.

**Observed:** The form always shows every mode-specific field:

- Sale price in ₹ (needed for Sell)
- Rent per hour in ₹ (needed for Rent)
- Deposit in ₹
- Available from (needed for Rent)
- Available to (needed for Rent)

Changing the `I want to` dropdown between `Sell` and `Rent` does not change which options/fields are displayed. This matches the earlier interest-form problem: fields are labelled with “needed for Sell/Rent” instead of the form adapting to the selected mode.

**Needed change (later):** Make the listing creation options change based on whether the listing is to be sold or rented:

- Sell: show sale price and hide rent-only fields (rent per hour, availability dates; deposit should be hidden unless it is valid for both modes by rule).
- Rent: show rent per hour and availability dates, and hide sale price (again, decide deposit visibility by rule).

Keep the backend validation in `check_listing_form()` / `create_listing()` as the source of truth. Note: the fixed stack forbids JavaScript, so the later fix must use an allowed approach (for example, separate Sell/Rent forms or a server-side mode step) rather than adding JS.

## 2. Interest form has no quantity marker for Buy or Rent

**RESOLVED 2026-12-17:** The interest form now has a quantity input, records store quantity, record boxes display it, and pricing uses buy price × quantity or hourly rate × started hours × quantity.

**Where:** interest form (`app/web/pages/interest_form.html`) and transaction records (`app/transactions/`).

**Observed:** When an interested person opens a listing and chooses Buy or Rent, the form asks only for the transaction type and, for Rent, the rent start/end dates. There is no quantity field or marker showing how many units the interested person wants to buy or rent.

**Current backend/UI behaviour:** `express_interest()` in `app/transactions/service.py` reads only `type`, `rent_start`, and `rent_end`. `transaction_records` has no quantity column, and `app/transactions/cards.py` does not display a quantity in record boxes.

**Needed change (later):** Add a quantity marker/input for interested users for both Buy and Rent. The chosen quantity should be validated, stored with the transaction record, and shown in the owner/recipient record boxes. The fix must also decide whether quantity changes pricing (for example, buy total = price x quantity, rent total = hourly rate x hours x quantity) and keep that rule consistent between the form, backend validation, and displayed records.

## 3. Missing listings redirect instead of returning a real 404

**RESOLVED 2026-12-17:** Invalid IDs and missing listings now render `not_found.html` with HTTP 404. This section is kept as a history note.

**Where:** `GET /listings/<id>` in `app/listings/routes.py`.

**Observed:** A missing listing flashes a message and redirects to `/discover` with a 302 response.

**Needed change (later):** Return a proper 404 status with a simple plain-HTML not-found page. This is better for SEO and correctness.

## 4. Private/demo pages are not marked `noindex`

**OUT OF SCOPE (beginner version):** not planned for the simple version; kept as an idea for later.

**RESOLVED 2026-12-27:** `noindex_response()` adds `X-Robots-Tag: noindex, nofollow` to `/profiles`, `/listings/new`, `/my-listings`, and `/my-records`; `/robots.txt` also disallows those routes and the POST action routes.

**Where:** private pages such as `/profiles`, `/discover`, `/listings/<id>`, `/listings/new`, `/my-listings`, and `/my-records`.

**Observed:** These pages depend on signed-in session state and are not useful public search results. There is no robots meta tag or response header controlling indexing.

**Needed change (later):** Add `noindex, nofollow` using a meta tag or `X-Robots-Tag` response header for private/demo pages. Keep the public home page indexable if it is meant to be the landing page.

## 5. “Price is negotiable” marker in listing creation form needs better UI

**RESOLVED 2026-12-17, REVISED 2026-12-17:** The restored listing creation form shows a visible `badge badge-negotiable` marker reading exactly “Price Negotiable” on the negotiable checkbox row, with the same mode-neutral wording for Sell and Rent. The stored `negotiable` / `yes` checkbox still works and keeps its checked state. This section is kept as a history note.

**Where:** listing creation form (`app/web/pages/listing_form.html`).

**Observed:** The negotiable option is currently a plain checkbox row:

`Price is negotiable` + a bare checkbox (`name="negotiable" value="yes"`).

It does not look like a clear marker/toggle, and its purpose is not visually connected to the price/rent fields. On a rent listing, the label still says “Price is negotiable” even though the form is about rent per hour.

**Needed change (later):** Improve the UI for the negotiable marker so it is obvious and readable. For example, use a clearer label such as “This amount is negotiable” or mode-aware wording (“Sale price is negotiable” / “Rent is negotiable”), and present it as a visible badge/toggle-style marker that sits near the relevant amount field. Keep the stored token name and values (`negotiable`, `yes`) unchanged unless the backend contract is updated.

## SEO changes

**Scope note:** Most app pages are behind the profile picker / sign-in flow. Search engines cannot see `/discover`, `/listings/<id>`, `/my-listings`, or `/my-records` unless they sign in. Before investing heavily in SEO, decide whether listings should ever become public/indexable. If they stay private, use `noindex` on private/demo pages. If they become public, several route/page token changes will need to be reflected in the spec.

### 6. No per-page title and description tokens

**OUT OF SCOPE (beginner version):** not planned for the simple version; kept as an idea for later.

**Where:** `app/web/render.py` and all full-page templates under `app/web/pages/`.

**Observed:** Page titles are static in each HTML file. Listing detail, discover, and other pages do not receive a dynamic title based on their content. There are no shared `{{page_title}}` / `{{page_description}}` tokens.

**Needed change (later):** Add shared SEO tokens through `render()` and pass page-specific values from routes. Examples: `Scientific calculator — CampusLoop`, `Discover listings — CampusLoop`, and `My transaction records — CampusLoop`. Escape all text values before output.

### 7. No meta description on full pages

**OUT OF SCOPE (beginner version):** not planned for the simple version; kept as an idea for later.

**Where:** full-page templates under `app/web/pages/`.

**Observed:** Pages do not include a `<meta name="description" ...>` tag.

**Needed change (later):** Add a meta description to every full page. Keep each description short, plain text, escaped, and specific to the page purpose.

### 8. Some link text is too vague

**OUT OF SCOPE (beginner version):** not planned for the simple version; kept as an idea for later.

**Where:** full-page templates, especially listing detail.

**Observed:** Links such as `Back to Discover` give little context to search engines or screen readers.

**Needed change (later):** Use descriptive link text where practical, such as `Back to campus listings`, while keeping URLs unchanged.

### 9. Heading structure should be reviewed and standardised

**OUT OF SCOPE (beginner version):** not planned for the simple version; kept as an idea for later.

**Where:** all full pages.

**Observed:** The project uses headings, but the structure is not consistently treated as an SEO/accessibility contract. For example, record boxes use record titles as `<h3>` elements, while other card areas may not have equally clear section hierarchy.

**Needed change (later):** Use one clear `<h1>` per page, logical `<h2>` sections, and `<h3>` only under those sections. Do not skip heading levels.

### 10. No canonical URLs

**OUT OF SCOPE (beginner version):** not planned for the simple version; kept as an idea for later.

**Where:** full-page templates, especially search and listing pages.

**Observed:** Pages do not declare a canonical URL. Search URLs such as `/discover?search=calculator` can produce duplicate-looking pages.

**Needed change (later):** Add `<link rel="canonical" href="...">` to full pages. For search results, decide whether to canonicalise to `/discover` or keep the query-specific URL if those results are intentionally public/indexable.

### 11. No Open Graph / social preview metadata

**OUT OF SCOPE (beginner version):** not planned for the simple version; kept as an idea for later.

**Where:** public full pages.

**Observed:** There are no `og:title`, `og:description`, `og:type`, or `twitter:card` tags.

**Needed change (later):** Add basic Open Graph / Twitter preview metadata to public pages. This is low priority for the signed-in demo, but useful if the home page or public listing pages are shared.

### 12. No `robots.txt` / `sitemap.xml` strategy

**OUT OF SCOPE (beginner version):** not planned for the simple version; kept as an idea for later.

**Where:** site root / Flask routes.

**Observed:** The app has no robots or sitemap strategy.

**Needed change (later):** Add `/robots.txt` and `/sitemap.xml` only if public, indexable pages exist. The sitemap should include only public URLs that should be indexed. This may require updating the fixed route table.

### 13. Structured data needs a spec decision; avoid JSON-LD for now

**OUT OF SCOPE (beginner version):** not planned for the simple version; kept as an idea for later.

**RESOLVED 2026-12-27:** listing detail uses plain-HTML microdata (`itemscope`/`itemtype` on the main detail box with `itemprop="name"` and `itemprop="description"`); no `<script>` or JSON-LD was added.

**Where:** listing detail pages.

**Observed:** Structured data such as listing title, price, category, mode, and availability would be useful for SEO, but JSON-LD normally needs a `<script>` tag.

**Needed change (later):** Do not add JSON-LD while the fixed stack forbids JavaScript/script tags. If structured data is required, update the spec first or use an allowed markup approach.

## UI integrity and design scan findings (2026-12-19)

Read-only scan across templates, CSS, render, routes, card builders, auth wiring, config, seed and checks (no source fixes applied).

### 14. Orphan login/signup pages conflict with the live auth contract

**RESOLVED 2026-12-20:** the orphan login.html and signup.html pages were deleted.

**Where:** `app/web/pages/login.html`, `app/web/pages/signup.html`, `app/auth/routes.py`, `AGENTS.md`.

**Observed:** `login.html` and `signup.html` exist, but there are no `/login` or `/signup` routes (`check_flow.py` expects 404). The forms post to missing endpoints and do not include `{{csrf_input}}`. The pages are not in the AGENTS page/token contract and do not match the active `profile_picker` auth model. They still look like real pages because they use the standard skeleton/classes.

**Needed change (later):** Either remove the orphan pages or fully wire them into the agreed auth contract (routes, CSRF, tokens, AGENTS/check updates). Do not leave dead forms in the UI.

### 15. Listing form default mode shows the wrong field set

**RESOLVED 2026-12-27:** `updateModeFields()` now hides and disables both mode field sets until `sell` or `rent` is selected.

**Where:** `app/web/pages/listing_form.html`.

**Observed:** `updateModeFields()` treats any mode other than `sell` as rent. On first load the mode is `""` ("Choose sell or rent"), so the page shows rent-only fields (rent per hour, deposit, rent dates) while sell price is hidden/disabled. The visible select state and visible fields are inconsistent until the user changes mode.

**Needed change (later):** Make the initial/default state neutral or explicitly aligned with the selected mode, while keeping the existing allowed JS exception and server-side validation as the source of truth.

### 16. Status/type labels are inconsistent and raw

**RESOLVED 2026-12-27:** listing cards use `format_status()` and record boxes use `format_record_type()` / `format_record_status()` for readable labels.

**Where:** `app/listings/cards.py`, `app/listings/routes.py`, `app/transactions/cards.py`.

**Observed:** Listing cards show raw lowercase statuses (`available/reserved/completed`) via `escape(listing["status"])`, while listing detail shows formatted labels via `format_status()` (`Available/Reserved/Completed`). Transaction records show raw codes such as `rent/buy` and `interested/handed_over/completed`; `handed_over` is unfriendly as a raw underscore value.

**Needed change (later):** Use consistent, user-facing labels for statuses/types across cards, detail, and record boxes (for example map `handed_over` to `Handed over`).

### 17. Discover search label/layout is awkward

**RESOLVED 2026-12-27:** the accessible search label is visually hidden with `.search-label` in `app/static/css/style.css`.

**Where:** `app/web/pages/discover.html`, `app/static/css/style.css`.

**Observed:** The search form has a visible `<label>Search by title</label>` inside `.search-row` (a flex row) and also uses the same text as placeholder. `.search-row` has no label styling, so the label competes with the input/button and crowds the layout.

**Needed change (later):** Keep an accessible label, but style it appropriately (or visually hide it) so the search row layout stays clean and non-redundant.

### 18. Empty-state messages are rendered inside card grids

**RESOLVED 2026-12-27:** empty-state messages now use dedicated tokens rendered outside `.card-grid` on discover and my-listings.

**Where:** `app/web/pages/discover.html`, `app/web/pages/my_listings.html`, `app/listings/routes.py`.

**Observed:** When there are no listings, routes inject `<p class="empty-message">...</p>` into `{{listing_cards}}`, which sits inside `<div class="card-grid">`. The empty message becomes a grid item instead of a normal block message.

**Needed change (later):** Render empty-state messages outside the grid container (or use a dedicated empty-state token/section).

### 19. Rent interest form copy/validation cues are slightly misleading

**RESOLVED 2026-12-27:** `build_interest_section()` uses context-aware rent copy and marks rent start/end as `required`.

**Where:** `app/listings/routes.py` (`build_interest_section`), `app/web/pages/interest_form.html`.

**Observed:** For rent listings the form says "Rent start and end are needed only if you choose Rent." even though the user is already on a rent listing. Rent start/end inputs also lack `required`, so browser feedback is weaker than the server-side validation.

**Needed change (later):** Make the rent-only copy context-aware and align browser cues with the existing server validation rules.

### 20. Listing form uses inline styles for negotiable control

**RESOLVED 2026-12-27:** presentation rules live in `.negotiable-row` in `app/static/css/style.css`, and the negotiable badge token no longer carries an inline style.

**Where:** `app/web/pages/listing_form.html`.

**Observed:** The negotiable row/label uses inline `style` attributes (`font-size: 16px; display: inline; margin-right: 4px;`) instead of CSS classes.

**Needed change (later):** Move these presentation rules into shared CSS classes to keep styling consistent with the rest of the UI.

### 21. No styled global 404 for unknown routes

**RESOLVED 2026-12-27:** `register_error_handler(404, ...)` in `app/web/routes.py` renders the styled `not_found.html` skeleton with HTTP 404.

**Where:** app route handling (no global 404 handler); `app/web/pages/not_found.html` is used only for missing listing detail.

**Observed:** Unknown routes fall back to Flask's default unstyled 404 page, which is off-brand and inconsistent with the rest of the UI.

**Needed change (later):** Add a styled global 404 page/handler that fits the existing page skeleton and navigation.

### 22. Detail page emits empty deposit/availability lines

**RESOLVED 2026-12-27:** `build_deposit_line()` and `build_availability_line()` carry their own line breaks and are placed inline in `listing_detail.html`, so empty rows leave no gap.

**Where:** `app/web/pages/listing_detail.html`, `app/listings/cards.py`.

**Observed:** `{{listing_deposit}}` and `{{availability_line}}` are always present in the template; when empty they render as blank lines/gaps in markup.

**Needed change (later):** Render these detail rows conditionally so the detail list has no empty gaps.

## Commit plan

Steady checkpoints for the pending issues above, starting from the `before-cleanup` version (`f8b2092`). Each checkpoint adds a dated `AI_LOG.md` entry, passes `python check_flow.py` (`ALL CHECKS PASSED`), and is committed before the next step starts. The git commands are run by the human.

- **C0 — Add commit plan to TO-DO-LIST.md:** this section.
- **C1 — Remove orphan login and signup pages:** issue 14 (Person B).
- **C2 — Fix listing form default mode and move negotiable styles to CSS:** issues 15 and 20 (Person B).
- **C3 — Tidy discover search label layout:** issue 17 (Person B).
- **C4 — Render empty-state messages outside card grids:** issue 18 (Person B pages, Person A routes, `AGENTS.md` token list).
- **C5 — Make rent interest copy and cues context-aware:** issue 19 (Person A routes, Person B form).
- **C6 — Use consistent user-facing status and type labels:** issue 16 (Person A listings, Person C transactions, `check_flow.py`).
- **C7 — Omit empty deposit and availability detail rows:** issue 22 (Person A cards, Person B detail page).
- **C8 — Add styled global 404 handler:** issue 21 (Person A app, Person B `not_found.html`, `AGENTS.md`).
- **C9 — Add per-page title and description tokens:** issues 6 and 7 (`app/web/render.py`, all full pages, routes, `AGENTS.md`).
- **C10 — Improve link text and heading structure:** issues 8 and 9 (all full pages, `AGENTS.md`).
- **C11 — Add canonical URLs and social preview metadata:** issues 10 and 11 (`app/web/render.py`, full pages, routes, `AGENTS.md`).
- **C12 — Add robots.txt and sitemap.xml:** issue 12 (`app/web/routes.py`, `AGENTS.md`, `EXPLAIN.md`).
- **C13 — Add noindex on private pages and listing microdata:** issues 4 and 13 (`app/web/render.py`, private pages, listing detail/cards, `AGENTS.md`, `TO-DO-LIST.md`); microdata uses plain HTML only because the fixed stack forbids JavaScript.

## Active queue — deployable website on Render (2026-12-27) — COMPLETE (D0–D13, 2026-12-29)

Current goal: turn the finished single-college physics mini project into a deployed website on **Render**. `AGENTS.md` has been overhauled for this phase: beginner-only restrictions (Flask-only, no classes, no JS, no try/except) are revoked; env-based config, Gunicorn `app:app`, CSRF/escape/parameterised SQL and `GET /health` are now the rules. The SH110 physics deliverables and `Report/` are finished history, so S1 #1 below is closed and no longer in the queue.

Each checkpoint: add a dated `docs/AI_LOG.md` entry, run `python -m tests.check_flow` → `ALL CHECKS PASSED` and `python tests/_doc_check.py` → `OK: documents match the code`, then make one meaningful commit (the human runs all git commands).

### P0 — Deployability (selected first workstream)

- **D1 — Environment-based config and secure session cookies (Person A) — DONE 2026-12-27 (`5659dfb`):** `app/config.py` reads `SECRET_KEY`, `DATABASE_PATH` and `SESSION_COOKIE_SECURE` from environment variables with safe local defaults and fails loudly when `SECRET_KEY` is unset in production; `app/__init__.py` applies `SESSION_COOKIE_HTTPONLY=True`, `SESSION_COOKIE_SAMESITE='Lax'` and the secure flag; `.gitignore` ignores `.env`. Covers the config half of S3 #11.
- **D2 — Health endpoint (Person C, `app/web/routes.py`) — DONE 2026-12-27 (`867294a`):** `GET /health` returns a small plain-text or JSON status with no secrets or user data; update `AGENTS.md` (which already lists `/health` as planned) and add a check in `tests/check_flow.py`.
- **D3 — Render blueprint and Gunicorn entry (Person C) — DONE 2026-12-27 (`05615f1`):** `render.yaml` with the `web` service, `gunicorn app:app` start command, env vars and a persistent disk for `data/campusloop.db`; pin Flask and Gunicorn in `requirements.txt`; keep `app:app` as the WSGI entry point.
- **D4 — CI checks workflow (Person C) — DONE 2026-12-27 (`a7750ec`):** `.github/workflows/checks.yml` running `python -m tests.check_flow`, `python tests/_doc_check.py` and `python tests/_phase_check.py 7` on push/PR; document it in `README.md`. Addresses S2 #4.

### P1 — Security (before opening public sign-up)

- **D5 — Real authentication to replace the profile picker (Person C) — DONE 2026-12-28:** Werkzeug-hashed passwords, `/login`, `/signup`, `/logout` with CSRF and server-side permission checks; updated `app/db.py`, `app/auth/`, `app/users/repository.py`, `app/seed/run_seed.py`, `app/web/pages/`, `app/web/render.py`, route guards, `AGENTS.md`, docs, `tests/check_flow.py`, `tests/_doc_check.py` and `tests/_phase_check.py 7`. Addresses S1 #2.
- **D6 — Seed and persistence separation (Person C) — DONE 2026-12-28:** `app` calls `create_tables()` at startup (`CREATE TABLE IF NOT EXISTS`, creates the DB folder); `app/seed/run_seed.py` remains the manual reset command and is not on the startup path; `tests/check_flow.py` verifies an account survives a startup-style `create_tables()` call.

### P2 — Product gaps from the cross-project comparison

- **D7 — Cancel/withdraw path for `interested` records (Person C) — DONE 2026-12-29:** added `POST /records/<id>/cancel` with CSRF and participant checks; interested records can be cancelled by owner or recipient, cancellation makes the reserved listing available again, handed-over/completed records cannot be cancelled; updated transactions service/repo/cards/routes, `AGENTS.md`, docs and `tests/check_flow.py` (z31-z36). Addresses S2 #5.
- **D8 — Category and sell/rent filters on `/discover` (A + B) — DONE 2026-12-29:** `GET /discover` now accepts `category` and `mode` query params alongside `search`; added visible SQL filter variants in `app/listings/repository.py`, option builders in `app/listings/cards.py`, native `select` fields in `app/web/pages/discover.html`, updated `AGENTS.md`, docs and `tests/check_flow.py` (z37-z42). Addresses S3 #7.
- **D9 — Campus-safety note and optional interest message (A + B + C) — DONE 2026-12-29:** added public-meetup / no-payment-in-app safety notes to `listing_detail.html` and `interest_form.html`; added an optional plain-text `message` field (max 300 chars) on interest, stored on `transaction_records.message` via `?` SQL parameters and escaped on `my_records`. Updated `app/db.py`, transactions service/repo/cards, pages, docs and `tests/check_flow.py` (z43-z47). Note: local DBs created before D9 need a reseed (`python -m app.seed.run_seed`) to add the `message` column. Addresses S3 #9 and S3 #10 (no chat, ratings or verification added).
- **D10 — Optional listing photos with upload validation (A + B) — DONE 2026-12-29:** added `UPLOAD_FOLDER` (`/data/uploads` on Render disk, `data/uploads` locally, gitignored) and `MAX_PHOTO_BYTES` (2 MB) in `app/config.py` with `MAX_CONTENT_LENGTH` on the Flask app; photo size and magic-byte validation (`check_listing_photo`) and random-name saving (`save_listing_photo`) in `app/listings/service.py`; `listings.photo_filename` column; `multipart/form-data` file input on `listing_form.html`; photo display on detail/cards with icon fallback; signed-in-only `GET /uploads/<filename>` serving; 413 handler flashes and redirects to `/listings/new`. Updated `render.yaml`, `.gitignore`, `AGENTS.md`, docs and `tests/check_flow.py` (z48-z53). Existing local DBs need one `python -m app.seed.run_seed` reset to add `photo_filename`. Addresses S3 #8.

### P3 — Documentation and history

- **D11 — Deployment docs (Person A) — DONE 2026-12-29:** `README.md`, `docs/CODE_MAP.md` and `docs/EXPLAIN.md` now describe all env vars (`SECRET_KEY`, `DATABASE_PATH`, `UPLOAD_FOLDER`, `SESSION_COOKIE_SECURE`, `RENDER`/`FLASK_ENV`, `PORT`), the Gunicorn `app:app` start command on `$PORT`, manual seed/reset behavior vs startup `create_tables()`, `/health` (`200 ok` plain text), Render Blueprint/disk steps and known limits (single SQLite disk, demo college signup, demo passwords/no reset flow, no payments/chat/moderation, no auto-migrations, local-disk photos). Completes S3 #11.
- **D12 — Stale code-flow deliverables (Person B, outside `Project/`) — DONE 2026-12-29:** labeled all four `Understanding_code_flow/deliverable_1..4` HTML entry points with a visible "HISTORICAL SNAPSHOT (`before-cleanup`)" banner, added `Understanding_code_flow/README.md` explaining that they describe pre-cleanup code (profile picker, old modules/CSS) kept for the finished physics mini project, and added top notes to each deliverable's `README.md`/`PLAN.md`. Code/data files were not rewritten. Addresses S2 #3.
- **D13 — Closed / no action — CONFIRMED 2026-12-29:** S1 #1 (physics mini project done), S2 #6 (presentation/demo evidence finished), S4 #12 and S4 #13 (no REST API, AI/chat/dealer-pool parity intentionally out of scope unless requested) stay closed; no files changed for D13 itself.

### Checkpoints completed so far

- **D0 — Overhaul `AGENTS.md` (2026-12-27):** replaced the beginner-cleanup rules with the deployable-website rules; no code changes.
- **D1 — Env config and secure cookies (2026-12-27):** `5659dfb`.
- **D2 — `GET /health` (2026-12-27):** `867294a`.
- **D3 — Render blueprint and pinned dependencies (2026-12-27):** `05615f1`.
- **D4 — CI checks workflow (2026-12-27):** `a7750ec`.
- **D5 — Password authentication (2026-12-28):** replaced the profile picker with `/login`, `/signup`, `/logout` and hashed passwords.
- **D6 — Seed and persistence separation (2026-12-28):** startup creates tables without wiping data; seed remains a manual reset command.
- **D7 — Cancel/withdraw path (2026-12-29):** interested records can be cancelled safely and the listing becomes available again.
- **D8 — Discover category/mode filters (2026-12-29):** `/discover` filters by search, category and sell/rent mode.
- **D9 — Safety note and optional interest message (2026-12-29):** public-meetup safety notes on detail/interest form and a stored, escaped optional message on interest records.
- **D10 — Optional listing photos (2026-12-29):** validated image uploads on new listings, stored on the persistent upload folder and served only to signed-in users.
- **D11 — Deployment docs (2026-12-29):** README, code map and explainer cover env vars, Gunicorn, seed/reset, `/health` and known limits.
- **D12 — Code-flow snapshots labeled (2026-12-29):** external `Understanding_code_flow` deliverables marked historical `before-cleanup` snapshots.

## Cross-project comparison — original severity order (2026-12-27, revised 2026-12-27)

Sources: the seven sibling folders in `Same-Project-By-Others` (summarised in `PROJECT_COMPARISON.md`), `Other_docs/campusloop-plan.md`, `Other_docs/CampusLoop_Project_Review.docx`, `Other_docs/session-eaff2b66-3081-47dc-a349-81b4e9463cc4.md` (SH110 mini-project brief), and `Understanding_code_flow/`. Items are ordered from most to least severe. This section is the evidence behind the active queue above; "fits stack" / "needs waiver" refer to the old beginner rules and are superseded by the overhauled `AGENTS.md`.

### S1 — Critical

1. **No Physics / real-world phenomenon link — CLOSED 2026-12-27.**
   Evidence: SH110 brief required "Exploring Physics: Exploration and investigation of various Physics-related Real-world phenomenon/applications and demonstrating through demo experiment, Model, Explanatory video"; siblings 3, 4, 5, 6 each tie their product to a concrete investigated/application domain. Our report is submitted under Engineering Physics, but `campusloop-plan.md` revision 1–2 removed the Applied Physics framing and embodied-energy metric, and `Report/CampusLoop_Project_Report.md` §2 discusses only Flask/SQLite/HTML.
   Status: the physics mini project aspect is finished; no action for the deployable-website phase. See D13.

2. **Profile picker allows impersonation; no real identity check — CLOSED as D5 (2026-12-28).**
   Evidence: `campusloop - 2` and `campusloop - 5` have real authentication and role checks; our `tests/check_flow.py` confirms any seeded profile can be chosen and `AGENTS.md` routes are `/profiles` + `/profiles/choose` only. `campusloop-plan.md` §8 wanted auth behind a replaceable interface, which cleanup removed.
   Status: D5 replaced the profile picker with Werkzeug-hashed passwords, `/login`, `/signup` and `/logout`, and a fresh session on sign-in. Owner: Person C.

### S2 — High

3. **Four code-flow deliverables describe pre-cleanup code — CLOSED as D12 (2026-12-29).**
   Evidence: `Understanding_code_flow` deliverables 1–4 still reference `AuthProvider`, `ProfilePickerAuth`, `other_college_section`, `get_other_college_listings`, four CSS files, and `app/seed/colleges.py` — all deleted in cleanup phases 1–7.
   Status: D12 labeled all four deliverables explicitly as historical snapshots of `before-cleanup` (HTML banners + top-level README + per-deliverable README/PLAN notes) rather than rewriting finished physics deliverables. Owner: Person B; outside `Project/`.

4. **No CI or independent test suite beyond the single flow script — CLOSED as D4 (2026-12-27).**
   Evidence: `campusloop - 2`, `CDD_Project - 4`, `campusloop - 5`, and `Campusloop - 6` all have pytest suites, and 2, 4, 5 have GitHub Actions workflows; our repo previously had no workflow.
   Status: D4 added `.github/workflows/checks.yml` running `python -m tests.check_flow`, `python tests/_doc_check.py` and `python tests/_phase_check.py 7` on push/PR, documented in `README.md` (no new packages). Owner: Person C.

5. **Incomplete transaction lifecycle (no cancel / return path) — CLOSED for cancel as D7 (2026-12-29).**
   Evidence: `transaction_records.status` lists `cancelled` but no route uses it; `CampusLoop_Project_Review.docx` §4 states "No chat, ratings or cancel option yet"; siblings 2 (return/overdue/fines), 4 (QR handover + 7-day loan return), and 5 (orders/requests) model a fuller lifecycle.
   Status: D7 added a guarded cancel/withdraw action for `interested` records (owner or recipient) with CSRF, participant checks, and listing re-availability. A rent return/damage path remains future scope. Owner: Person C.

6. **No presentation/demo evidence artifacts (screenshot, video, viva sheet) — CLOSED 2026-12-27.**
   Evidence: SH110 brief asks for "demo experiment, Model, Explanatory video"; `campusloop - 3` ships `assets/campusloop-screenshot.png` + `JUDGES_GUIDE.md`, `CDD_Project - 4` ships a Figma mockup and UX spec, `Campusloop - 6` ships eval/red-team/reflection docs; our `Report/` has text and a logo only.
   Status: physics mini project deliverables are finished; no action for the deployable-website phase. See D13.

### S3 — Medium

7. **Discover search is title-only; no category or mode filter — CLOSED as D8 (2026-12-29).**
   Evidence: `CAMPUSLOOP - 3` has category filters, `CDD_Project - 4` has category/mode/block filters, `campusloop - 5` has database-backed search; previously `GET /discover?search=` matched title only.
   Status: D8 added optional category and sell/rent `select` filters using visible SQL in `app/listings/repository.py` and native form fields in `discover.html` (updated `AGENTS.md` and `tests/check_flow.py`). Owners: A + B.

8. **No item photos or richer listing evidence — CLOSED as D10 (2026-12-29).**
   Evidence: `CAMPUSLOOP - 3` (photo feedback), `campusloop - 5` (uploads), `campusloop - 7` (image cards); previously our cards used a category icon only.
   Status: D10 added optional local image upload with 2 MB size and file-signature validation, signed-in `GET /uploads/<filename>` serving, and env-configured `UPLOAD_FOLDER` (`/data/uploads` on Render's persistent disk). Owners: A + B.

9. **No campus-safety / trust cues for meetups and handover — CLOSED for safety notes as D9 (2026-12-29).**
   Evidence: `CAMPUSLOOP - 3` gives campus safety reminders and discourages sharing private information; `campusloop - 5` has seller verification and trust levels; `CDD_Project - 4` has TrustLend and trust metrics.
   Status: D9 added public-meetup / no-payment-in-app safety notes on listing detail and interest form. Ratings, admin moderation and verification stay in future scope unless approved.

10. **No buyer-seller contact or note on interest — CLOSED as D9 (2026-12-29).**
    Evidence: `campusloop - 5` has product-linked chat, `CAMPUSLOOP - 3` drafts buyer messages; previously the interest form recorded quantity and rent dates only.
    Status: D9 added a single optional plain-text `message` field (max 300 chars) on `interest_form`, stored on `transaction_records.message` and escaped on display in `my_records`. Chat stays out of scope. Owners: C + A + B.

11. **Deployment / operational readiness undocumented — CLOSED 2026-12-29 (D1-D4, D11).**
    Evidence: `campusloop - 5` has `render.yaml`, `/health`, and Gunicorn; `CDD_Project - 4` has Docker Compose, healthchecks and monitoring; our `README.md` covers local run in three commands only.
    Status: env-based config and secure cookie flags (D1), `GET /health` (D2), Render blueprint + Gunicorn (D3), CI workflow (D4), and deployment docs in `README.md` (D11) are all complete.

### S4 — Low / out of scope under current rules

12. **No API contract, design-pattern doc, or UX specification.**
    Evidence: `campusloop - 2` has `openapi.yaml` + `docs/design-patterns.md`, `CDD_Project - 4` has `UX_Design_Thinking_Spec.md`; ours relies on `AGENTS.md`, `docs/CODE_MAP.md`, `docs/EXPLAIN.md`.
    Required: no code change; optionally add a short "scope decision" note to `docs/EXPLAIN.md` explaining why an HTML-only app has no REST API and no ORM. Do not edit `Report/` (finished history).

13. **Feature parity items outside the deployable-website scope.**
    Evidence: `CAMPUSLOOP - 3` (Gemma AI assistant), `CDD_Project - 4` (depreciation valuation + dealer pool + Docker/Prometheus), `campusloop - 5` (MongoDB, admin roles, chat), `Campusloop - 6` (LLM + deterministic lost-and-found matcher), `campusloop - 1` (Tkinter desktop), `campusloop - 7` (Streamlit).
    Required: **no action** — keep in `campusloop-plan.md` §15 Future prospects. Implementing any of these needs an explicit step; the overhauled `AGENTS.md` still forbids ORM, async, background threads in the request path, CSS frameworks, CDN links, npm and frontend build steps, and allows new dependencies only when approved.
