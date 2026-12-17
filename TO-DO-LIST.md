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

**Where:** `app/web/render.py` and all full-page templates under `app/web/pages/`.

**Observed:** Page titles are static in each HTML file. Listing detail, discover, and other pages do not receive a dynamic title based on their content. There are no shared `{{page_title}}` / `{{page_description}}` tokens.

**Needed change (later):** Add shared SEO tokens through `render()` and pass page-specific values from routes. Examples: `Scientific calculator — CampusLoop`, `Discover listings — CampusLoop`, and `My transaction records — CampusLoop`. Escape all text values before output.

### 7. No meta description on full pages

**Where:** full-page templates under `app/web/pages/`.

**Observed:** Pages do not include a `<meta name="description" ...>` tag.

**Needed change (later):** Add a meta description to every full page. Keep each description short, plain text, escaped, and specific to the page purpose.

### 8. Some link text is too vague

**Where:** full-page templates, especially listing detail.

**Observed:** Links such as `Back to Discover` give little context to search engines or screen readers.

**Needed change (later):** Use descriptive link text where practical, such as `Back to campus listings`, while keeping URLs unchanged.

### 9. Heading structure should be reviewed and standardised

**Where:** all full pages.

**Observed:** The project uses headings, but the structure is not consistently treated as an SEO/accessibility contract. For example, record boxes use record titles as `<h3>` elements, while other card areas may not have equally clear section hierarchy.

**Needed change (later):** Use one clear `<h1>` per page, logical `<h2>` sections, and `<h3>` only under those sections. Do not skip heading levels.

### 10. No canonical URLs

**Where:** full-page templates, especially search and listing pages.

**Observed:** Pages do not declare a canonical URL. Search URLs such as `/discover?search=calculator` can produce duplicate-looking pages.

**Needed change (later):** Add `<link rel="canonical" href="...">` to full pages. For search results, decide whether to canonicalise to `/discover` or keep the query-specific URL if those results are intentionally public/indexable.

### 11. No Open Graph / social preview metadata

**Where:** public full pages.

**Observed:** There are no `og:title`, `og:description`, `og:type`, or `twitter:card` tags.

**Needed change (later):** Add basic Open Graph / Twitter preview metadata to public pages. This is low priority for the signed-in demo, but useful if the home page or public listing pages are shared.

### 12. No `robots.txt` / `sitemap.xml` strategy

**Where:** site root / Flask routes.

**Observed:** The app has no robots or sitemap strategy.

**Needed change (later):** Add `/robots.txt` and `/sitemap.xml` only if public, indexable pages exist. The sitemap should include only public URLs that should be indexed. This may require updating the fixed route table.

### 13. Structured data needs a spec decision; avoid JSON-LD for now

**Where:** listing detail pages.

**Observed:** Structured data such as listing title, price, category, mode, and availability would be useful for SEO, but JSON-LD normally needs a `<script>` tag.

**Needed change (later):** Do not add JSON-LD while the fixed stack forbids JavaScript/script tags. If structured data is required, update the spec first or use an allowed markup approach.
