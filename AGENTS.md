# CampusLoop: rules for the coding agent

You are a typist. A human gives you numbered steps. Do exactly those steps.

## Behaviour
1. Do only what the step says. Do not add features, files, functions, routes or comments that the step did not ask for.
2. Use the exact file names, function names, token names and class names written in the step and in this file. Never rename them.
3. Edit only the files listed in the step. Never edit a file owned by another person.
4. If a step is unclear, something it needs is missing, or a check fails twice, STOP and tell the human exactly what is missing. Do not guess. Do not invent a workaround.
5. Do not refactor, reformat, optimise or improve working code.
6. Install nothing except Flask. Run only the commands the step lists.
7. When the step is done, print:
   (a) files created or changed;
   (b) for each file 4 lines: purpose / called by / reads or writes / breaks if removed;
   (c) the check output. Then stop and wait.
8. After every step, add a dated entry to `docs/AI_LOG.md` recording what changed before printing the step report.

## Fixed stack
Python 3, Flask, sqlite3 with visible SQL strings, plain HTML, hand-written CSS.
Never use: Jinja2 templates or render_template, Bootstrap or any CSS framework, an ORM, JavaScript except in `app/web/pages/listing_form.html` for mode-dependent fields, npm, async, threads, lambdas, comprehensions, decorators other than `@app.get` and `@app.post`, classes, try/except, try/finally, global variables (CAPITAL constants are allowed).

## Code style
- One function does one job, 30 lines or fewer. Split files only when responsibilities are clearer, not to meet an arbitrary line count.
- Full-word names (`create_listing`, not `mk_lst`). Plain `for` loops and `if` statements.
- Each Python file starts with a 3-5 line comment: what the file does and who calls it.
- Comments explain the reason for a step, not the syntax.
- Every route function is written inside `register_routes(app)` of its `routes.py`.
- Every value typed by a user is wrapped in `escape()` (`from html import escape`) before it goes into HTML.
- Dates are text like `2026-12-10T09:00`. An empty string `''` means not set.
- After a good POST: `return redirect(...)`. On a problem: `flash(message)`, then redirect back to the form page.
- `check_listing_form`, `express_interest`, `mark_handed_over` and `confirm_completion` return an error message, or `''` when all is fine.
- Every route except `'/'` and the `/profiles` routes starts with:
  ```python
  user = get_current_user()
  if user is None:
      return redirect('/profiles')
  ```
- A routes file may call its own feature's repository functions directly for a plain read with no rules. Anything with rules (validation, permissions, pricing) goes through the service.
- Database functions open their connection with `with closing(get_connection()) as connection:` so it always closes, even after an error. Do not write try/finally.
- A feature never touches another feature's tables. It calls that feature's service functions (or repository functions if it has no service).

## Ownership
- **Person A:** `app/__init__.py`, `app/config.py`, `app/db.py`, `app/users/`, `app/listings/`
- **Person B:** `app/web/`, `app/static/`, `tests/show_page.py`
- **Person C:** `app/auth/`, `app/transactions/`, `app/seed/`, `tests/check_flow.py`

## Routes
- `GET /` — home (B, `app/web/routes.py`)
- `GET /profiles` — profile picker (C)
- `POST /profiles/choose` — sign in (C)
- `POST /profiles/logout` — sign out (C)
- `GET /discover` — list, and `?search=` (A)
- `GET /listings/<id>` — detail (A)
- `GET /listings/new` — form (A)
- `POST /listings/create` — create (A)
- `GET /my-listings` — (A)
- `POST /listings/<id>/interested` — (C)
- `GET /my-records` — (C)
- `POST /records/<id>/handed-over` — (C)
- `POST /records/<id>/confirm` — (C)
- `GET /robots.txt` — crawler rules (B, `app/web/routes.py`)
- `GET /sitemap.xml` — public URL list (B, `app/web/routes.py`)
- Unknown routes — styled `not_found` page with HTTP 404 (B, `app/web/routes.py`)

## Functions other people call (exact names)
- `app/db.py`: `get_connection()`, `create_tables()`
- `app/auth/service.py`: `get_current_user()` (row with `id`, `name`, `college_id`, or `None`), `sign_in_user(user_id)`, `sign_out_user()`, `get_profiles_for_picker()`
- `app/users/repository.py`: `get_all_users_for_college(college_id)`, `get_user_by_id(user_id)`
- `app/listings/service.py`: `get_listing(listing_id)`, `check_listing_form(form)`, `create_listing(form, owner)`
- `app/listings/cards.py`: `build_listing_cards(listings)`, `build_price_text(listing)`, `build_mode_options(selected)`, `format_datetime(text)`, `get_icon_for_category(category)`
- `app/transactions/service.py`: `express_interest(listing_id, recipient, form)`, `mark_handed_over(record_id, user)`, `confirm_completion(record_id, user)`, `get_my_records(user_id)`
- `app/web/render.py`: `render(page_name, **tokens)`, `noindex_response(response)`

## Statuses
- **Listing:** `available`, `reserved`, `completed`
- **Record:** `interested`, `handed_over`, `completed` (`cancelled` exists in the table but is not built.)

## Pages in `app/web/pages` and their `{{tokens}}`
- `header` (fragment): `current_user_name` (signed-in name plus logout form, or signed-out text), `error_message` (`render()` fills both)
- `home`: `page_title`, `page_description`, `canonical_url`
- `profile_picker`: `page_title`, `page_description`, `canonical_url`, `profile_buttons`
- `discover`: `page_title`, `page_description`, `canonical_url`, `search_text`, `listing_cards`, `discover_empty_message`
- `listing_detail`: `page_title`, `page_description`, `canonical_url`, `listing_icon`, `listing_title`, `listing_negotiable_badge`, `listing_status`, `listing_description`, `listing_category`, `listing_mode_text`, `listing_price_text`, `listing_deposit`, `listing_condition`, `listing_pickup_area`, `owner_name`, `availability_line`, `interest_section`
- `interest_form` (fragment): `csrf_input`, `listing_id`, `rent_fields`
- `listing_form`: `page_title`, `page_description`, `canonical_url`, `csrf_input`, `title_value`, `description_value`, `category_options`, `mode_options`, `price_value`, `rent_per_hour_value`, `deposit_value`, `condition_options`, `pickup_area_value`, `negotiable_label`, `negotiable_checked`, `available_from_value`, `available_to_value`
- `not_found`: `page_title`, `page_description`, `canonical_url`, `not_found_title`, `not_found_message`
- `my_listings`: `page_title`, `page_description`, `canonical_url`, `active_listings`, `reserved_listings`, `completed_listings`, `active_empty_message`, `reserved_empty_message`, `completed_empty_message`
- `my_records`: `page_title`, `page_description`, `canonical_url`, `owner_records`, `recipient_records`

Every full page has the standard skeleton and puts `{{header}}` first inside `<body>`. Pages hold tokens only: no loops, no logic, except the small mode-field script in `app/web/pages/listing_form.html`. Each full page has one `<h1>`, `<h2>` for sections, and `<h3>` only under those sections; link text describes its destination.
Text tokens are escaped by the route. Tokens that hold HTML (cards, badges, options, buttons, logout form) are built in Python, with `escape()` on every user value.

## CSS classes (exact names)
`nav`, `nav-brand`, `nav-user`, `page`, `detail-box`, `card-grid`, `card`, `card-icon`, `card-title`, `card-meta`, `badge`, `badge-negotiable`, `badge-status`, `record-box`, `record-heading`, `form-box`, `form-row`, `search-row`, `inline-form`, `button`, `error-box`, `empty-message`, `footer`