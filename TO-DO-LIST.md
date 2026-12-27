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
