# URGENT_CHANGES.md

Pending UI issues for CampusLoop. These are not fixed yet.

## 1. Buy-only listing still shows rent instructions and rent inputs

**Where:** listing detail page (`app/web/pages/interest_form.html`), used by `GET /listings/<id>`.

**Observed:** When signed in as Aarav and viewing the seeded “Scientific calculator” listing (sell-only, `mode = sell`), the interest form only offers `Buy` in the type dropdown, but it still displays:

- `Rent start and end are needed only if you choose Rent.`
- `Rent costs the listed hourly rate for each started hour.`
- `Rent start` datetime input
- `Rent end` datetime input

This is misleading because a sell-only listing cannot be rented.

**Cause:** `interest_form.html` is a static fragment. It always renders the rent explanation rows and the `rent_start` / `rent_end` fields. Only `{{type_options}}` is mode-aware (`app/listings/cards.py:build_type_options`).

**Needed change (later):** Make the interest form mode-aware. For a sell-only listing, hide the rent explanation and rent datetime fields. For a rent-only listing, show the rent explanation and rent datetime fields. Keep the backend validation as the source of truth.

## 2. Handover / confirm controls are hard for the owner to find

**Where:** owner flow after a buyer/renter expresses interest.

**Observed:** After Aarav clicks “I’m interested” on the scientific calculator, Diya signed in and went to **My listings** (`/my-listings`) to check the listing. No handover or confirm action appears there. The actions exist only on **My records** (`/my-records`) in the “Items I listed (I am the owner)” record box.

**Current backend/UI behaviour:**

- `/my-listings` shows listing cards grouped by status only.
- `/my-records` shows transaction records and the action buttons:
  - `interested` + owner → “Mark as handed over”
  - `handed_over` → “Confirm completion”
  - `completed` → “Completed.”

**Needed change (later):** Improve discoverability so the owner can find the handover/confirm action from the listing itself or from My listings, while preserving the current auth checks: only the owner can hand over, and only record participants can confirm.

## 3. Listing creation form does not adapt to Sell vs Rent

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

## 4. “Price is negotiable” marker in listing creation form needs better UI

**Where:** listing creation form (`app/web/pages/listing_form.html`).

**Observed:** The negotiable option is currently a plain checkbox row:

`Price is negotiable` + a bare checkbox (`name="negotiable" value="yes"`).

It does not look like a clear marker/toggle, and its purpose is not visually connected to the price/rent fields. On a rent listing, the label still says “Price is negotiable” even though the form is about rent per hour.

**Needed change (later):** Improve the UI for the negotiable marker so it is obvious and readable. For example, use a clearer label such as “This amount is negotiable” or mode-aware wording (“Sale price is negotiable” / “Rent is negotiable”), and present it as a visible badge/toggle-style marker that sits near the relevant amount field. Keep the stored token name and values (`negotiable`, `yes`) unchanged unless the backend contract is updated.

## 5. Interest form has no quantity marker for Buy or Rent

**Where:** interest form (`app/web/pages/interest_form.html`) and transaction records (`app/transactions/`).

**Observed:** When an interested person opens a listing and chooses Buy or Rent, the form asks only for the transaction type and, for Rent, the rent start/end dates. There is no quantity field or marker showing how many units the interested person wants to buy or rent.

**Current backend/UI behaviour:** `express_interest()` in `app/transactions/service.py` reads only `type`, `rent_start`, and `rent_end`. `transaction_records` has no quantity column, and `app/transactions/cards.py` does not display a quantity in record boxes.

**Needed change (later):** Add a quantity marker/input for interested users for both Buy and Rent. The chosen quantity should be validated, stored with the transaction record, and shown in the owner/recipient record boxes. The fix must also decide whether quantity changes pricing (for example, buy total = price x quantity, rent total = hourly rate x hours x quantity) and keep that rule consistent between the form, backend validation, and displayed records.
