# TO-DO-LIST.md

Pending issues for CampusLoop. These are not fixed yet. Issues are ordered by urgency (most urgent first).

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

## Cross-project comparison — required changes in severity order (2026-12-27)

Sources: the seven sibling folders in `Same-Project-By-Others` (summarised in `PROJECT_COMPARISON.md`), `Other_docs/campusloop-plan.md`, `Other_docs/CampusLoop_Project_Review.docx`, `Other_docs/session-eaff2b66-3081-47dc-a349-81b4e9463cc4.md` (SH110 mini-project brief), and `Understanding_code_flow/`. Items are ordered from most to least severe. "Fits stack" means the change is possible under the current `AGENTS.md`; "Needs waiver" means `AGENTS.md` / `tests/check_flow.py` or the approved scope must be changed first. Nothing below is implemented yet.

### S1 — Critical

1. **No Physics / real-world phenomenon link (needs human decision).**
   Evidence: SH110 brief requires "Exploring Physics: Exploration and investigation of various Physics-related Real-world phenomenon/applications and demonstrating through demo experiment, Model, Explanatory video"; siblings 3, 4, 5, 6 each tie their product to a concrete investigated/application domain. Our report is submitted under Engineering Physics, but `campusloop-plan.md` revision 1–2 removed the Applied Physics framing and embodied-energy metric, and `Report/CampusLoop_Project_Report.md` §2 discusses only Flask/SQLite/HTML.
   Required: add a defensible physics/real-world investigation angle plus a short demo experiment, model, or explanatory video to the report and presentation, or obtain written faculty confirmation that a pure campus-marketplace web app satisfies the brief. Owner: all three; docs/demo only, fits stack.

2. **Profile picker allows impersonation; no real identity check.**
   Evidence: `campusloop - 2` and `campusloop - 5` have real authentication and role checks; our `tests/check_flow.py` confirms any seeded profile can be chosen and `AGENTS.md` routes are `/profiles` + `/profiles/choose` only. `campusloop-plan.md` §8 wanted auth behind a replaceable interface, which cleanup removed.
   Required: either (a) add password-based sign-in with SQLite and session handling (update `AGENTS.md`, `tests/check_flow.py`, `app/auth/`, and pages — **needs waiver** because of the fixed route table and no-classes rule), or (b) state the trust boundary honestly in `README.md`, the report and viva, and keep the profile picker as an explicit demo stand-in. Owner: Person C.

### S2 — High

3. **Four code-flow deliverables describe pre-cleanup code.**
   Evidence: `Understanding_code_flow/deliverable_1_visual_guide/campusloop_flow_atlas.html`, `deliverable_2_flask_explainer/explain_data.py`, and `deliverable_3_runtime_visualizer/visualizer_data.js` still reference `AuthProvider`, `ProfilePickerAuth`, `other_college_section`, `get_other_college_listings`, four CSS files, and `app/seed/colleges.py` — all deleted in cleanup phases 1–7.
   Required: regenerate/update those three deliverables from the current merged tree (or label them explicitly as historical snapshots of `before-cleanup`). Owner: Person B; fits stack.

4. **No CI or independent test suite beyond the single flow script.**
   Evidence: `campusloop - 2`, `CDD_Project - 4`, `campusloop - 5`, and `Campusloop - 6` all have pytest suites, and 2, 4, 5 have GitHub Actions workflows; our repo has `tests/check_flow.py`, `tests/_doc_check.py`, `tests/_phase_check.py` but no workflow.
   Required: add a GitHub Actions workflow that runs `python -m tests.check_flow` and `python tests/_doc_check.py` on push/PR, and document it in `README.md`. Fits stack (no new packages). Owner: Person C.

5. **Incomplete transaction lifecycle (no cancel / return path).**
   Evidence: `transaction_records.status` lists `cancelled` but no route uses it; `CampusLoop_Project_Review.docx` §4 states "No chat, ratings or cancel option yet"; siblings 2 (return/overdue/fines), 4 (QR handover + 7-day loan return), and 5 (orders/requests) model a fuller lifecycle.
   Required: add a guarded cancel/withdraw action for `interested` records in `app/transactions/service.py` and `routes.py` with `tests/check_flow.py` cases, and document the allowed status transitions. Fits stack. Owner: Person C.

6. **No presentation/demo evidence artifacts (screenshot, video, viva sheet).**
   Evidence: SH110 brief asks for "demo experiment, Model, Explanatory video"; `campusloop - 3` ships `assets/campusloop-screenshot.png` + `JUDGES_GUIDE.md`, `CDD_Project - 4` ships a Figma mockup and UX spec, `Campusloop - 6` ships eval/red-team/reflection docs; our `Report/` has text and a logo only.
   Required: capture current-app screenshots, record a short end-to-end demo video of the seeded flow, and add a one-page viva/explain-back sheet based on `docs/EXPLAIN.md`. Fits stack. Owner: all three.

### S3 — Medium

7. **Discover search is title-only; no category or mode filter.**
   Evidence: `CAMPUSLOOP - 3` has category filters, `CDD_Project - 4` has category/mode/block filters, `campusloop - 5` has database-backed search; our `GET /discover?search=` matches title only.
   Required: add optional category and sell/rent `select` filters using visible SQL in `app/listings/repository.py` and native form fields in `discover.html` (update `AGENTS.md` and `tests/check_flow.py`). Fits stack. Owners: A + B.

8. **No item photos or richer listing evidence.**
   Evidence: `CAMPUSLOOP - 3` (photo feedback), `campusloop - 5` (uploads), `campusloop - 7` (image cards); our cards use a category icon only (`campusloop-plan.md` §15).
   Required: decide explicitly — either keep category icons and document why (no file handling in the beginner build), or add optional local image upload with size/type validation and a static file route (**needs waiver** for new route and file handling). Owners: A + B.

9. **No campus-safety / trust cues for meetups and handover.**
   Evidence: `CAMPUSLOOP - 3` gives campus safety reminders and discourages sharing private information; `campusloop - 5` has seller verification and trust levels; `CDD_Project - 4` has TrustLend and trust metrics. Our detail page shows only pickup area.
   Required: add a short public-meetup / no-payment-in-app safety note on listing detail and interest form (fits stack, Person B); keep ratings, admin moderation and verification in future scope unless the human approves a scope change.

10. **No buyer-seller contact or note on interest.**
    Evidence: `campusloop - 5` has product-linked chat, `CAMPUSLOOP - 3` drafts buyer messages; our interest form records quantity and rent dates only, and `campusloop-plan.md` §15 excludes messaging.
    Required: keep chat out of scope, or add a single optional plain-text "message" field on `interest_form` stored with the record and escaped on display in `my_records` (fits stack). Owners: C + A + B.

11. **Deployment / operational readiness undocumented.**
    Evidence: `campusloop - 5` has `render.yaml`, `/health`, and Gunicorn; `CDD_Project - 4` has Docker Compose, healthchecks and monitoring; our `README.md` covers local run in three commands only.
    Required: document the demo run, seed/reset commands and known limits in `README.md`; add `/health` only if `AGENTS.md` route table is updated (**needs waiver**). Owner: Person A.

### S4 — Low / out of scope under current rules

12. **No API contract, design-pattern doc, or UX specification.**
    Evidence: `campusloop - 2` has `openapi.yaml` + `docs/design-patterns.md`, `CDD_Project - 4` has `UX_Design_Thinking_Spec.md`; ours relies on `AGENTS.md`, `docs/CODE_MAP.md`, `docs/EXPLAIN.md`.
    Required: no code change; optionally add a short "scope decision and comparison" appendix to `Report/CampusLoop_Project_Report.md` explaining why an HTML-only app has no REST API and why classes/design patterns are avoided. Fits stack.

13. **Feature parity items explicitly excluded by the approved plan / fixed stack.**
    Evidence: `CAMPUSLOOP - 3` (Gemma AI assistant), `CDD_Project - 4` (depreciation valuation + dealer pool + Docker/Prometheus), `campusloop - 5` (MongoDB, admin roles, chat), `Campusloop - 6` (LLM + deterministic lost-and-found matcher), `campusloop - 1` (Tkinter desktop), `campusloop - 7` (Streamlit).
    Required: **no action** — keep in `campusloop-plan.md` §15 Future prospects. Implementing any of these needs a human decision to change `AGENTS.md` (forbidden ORM, classes, extra dependencies, JS, npm, async, threads) and the two-week novice scope.
