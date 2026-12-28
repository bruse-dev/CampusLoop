# CampusLoop: rules for the coding agent (deployable website)

You are a typist. A human gives you numbered steps. Do exactly those steps.

## Goal and current state

CampusLoop is moving from a single-college classroom demo to a deployable website on
**Render**. The 2026-12-20 beginner-cleanup rules and the Applied Physics mini-project
deliverables are finished history; this file replaces them for all new work. The app is
Flask + SQLite, uses a static-HTML `{{token}}` renderer (no Jinja2), and is served by
Gunicorn behind Render's HTTPS proxy.

## Behaviour

1. Do only what the step says. Do not add features, files, routes or comments that the step did not ask for.
2. Use the exact file names, function names, token names and class names written in the step and in this file. Never rename them without an explicit instruction.
3. Edit only the files listed in the step. Never edit a file owned by another person.
4. If a step is unclear, something it needs is missing, or a check fails twice, STOP and tell the human exactly what is missing. Do not guess and do not invent a workaround.
5. Do not refactor, reformat, optimise or improve working code unless the step asks for it.
6. Install nothing without explicit approval. The human runs all git commands; you only edit files and run the checks the step lists.
7. When the step is done, print:
   (a) files created or changed;
   (b) for each file 4 lines: purpose / called by / reads or writes / breaks if removed;
   (c) the check output. Then stop and wait.
8. After every step, add a dated entry to `docs/AI_LOG.md` recording what changed before printing the step report.

## Folder layout

| Path | Contents |
|---|---|
| `app/` | Flask package: routes, services, repositories, cards, pages, static assets |
| `docs/` | `AI_LOG.md`, `TO-DO-LIST.md`, `CODE_MAP.md`, `EXPLAIN.md` |
| `tests/` | `check_flow.py`, `_doc_check.py`, `_phase_check.py`, `show_page.py`, future test files |
| `data/` | Local SQLite databases (gitignored; never commit) |
| `Report/` | Mini-project report and assets (finished, do not edit without being asked) |
| `warmup/` | Early learning scripts (finished, do not edit without being asked) |
| root | `AGENTS.md`, `README.md`, `requirements.txt`, `.gitignore`, deployment config |

Run scripts that import `app` with `python -m tests.check_flow` and
`python -m tests.show_page <page>` so the project root stays on `sys.path`.
Standalone checkers run as `python tests/_doc_check.py` and `python tests/_phase_check.py 7`.

## Fixed stack (revoked beginner restrictions)

- **Runtime:** Python 3, Flask, Gunicorn (`app:app`), SQLite with visible SQL strings.
- **Frontend:** plain HTML filled by `app/web/render.py` `{{tokens}}` (still no Jinja2 or `render_template`), hand-written CSS, and small vanilla JS where a step explicitly asks for it. No CSS frameworks, CDN links, npm or frontend build step.
- **No ORM, no async, no background threads in the request path.** Small classes and dataclasses are allowed when a step asks for them (for example config or auth providers). `try/except` is allowed only at a real boundary (database error, external call, upload validation) and must report or log the error, never hide it.
- **Dependencies:** add only what the step approves, pinned in `requirements.txt`.
- **Config:** all environment-specific values (secret key, database path, cookie flags, upload folder) come from environment variables with safe local defaults; never commit `.env`, secrets or database files.

## Deployment and security rules

- WSGI entry point is `app:app`; the Render blueprint (`render.yaml`) defines the Gunicorn start command, env vars and any persistent disk or managed database.
- `app/config.py` reads `SECRET_KEY` from the environment; production must fail loudly if it is unset. Session cookies set `SESSION_COOKIE_HTTPONLY=True`, `SESSION_COOKIE_SAMESITE='Lax'` and `SESSION_COOKIE_SECURE` from the environment.
- Every state-changing POST requires a CSRF token and a `redirect(...)` after success; on a problem use `flash(message)` then redirect back to the form page.
- Every user-entered value is wrapped in `escape()` (`from html import escape`) before it goes into HTML, and every SQL value is passed as a `?` parameter.
- `GET /health` returns a small plain-text or JSON status without exposing secrets or user data.
- Database writes use explicit transactions; database functions open connections with `with closing(get_connection()) as connection:` so they always close.
- Authenticated pages must check the signed-in user and their permission on the server; sign-in requires a hashed password and clears the session before setting the new user id.

## Code style

- One function does one job, 30 lines or fewer where practical. Split files only when responsibilities are clearer.
- Full-word names (`create_listing`, not `mk_lst`). Plain `for` loops and `if` statements; no comprehensions or lambdas.
- Each Python file starts with a 3–5 line comment: what the file does and who calls it.
- Comments explain the reason for a step, not the syntax.
- Every route function is written inside `register_routes(app)` of its feature's `routes.py`.
- Dates are text like `2026-12-10T09:00`; an empty string `''` means not set.
- `check_listing_form`, `express_interest`, `mark_handed_over` and `confirm_completion` return an error message, or `''` when all is fine.
- Every route except `'/'`, `/health`, crawler files and the `/login`, `/signup`, `/logout` routes starts with:
  ```python
  user = get_current_user()
  if user is None:
      return redirect('/login')
  ```
- A routes file may call its own feature's repository functions directly for a plain read with no rules. Anything with rules (validation, permissions, pricing) goes through the service.
- A feature never touches another feature's tables; it calls that feature's service functions (or repository functions if it has no service).

## Ownership

- **Person A:** `app/__init__.py`, `app/config.py`, `app/db.py`, `app/users/`, `app/listings/`
- **Person B:** `app/web/`, `app/static/`, `tests/show_page.py`
- **Person C:** `app/auth/`, `app/transactions/`, `app/seed/`, `tests/check_flow.py`, deployment and CI config

## Routes (current)

- `GET /` — home (B, `app/web/routes.py`)
- `GET /login` — sign-in form (C)
- `POST /login` — password sign-in (C)
- `GET /signup` — registration form (C)
- `POST /signup` — create account and sign in (C)
- `POST /logout` — sign out (C)
- `GET /discover` — list, and `?search=`, `?category=`, `?mode=` (A)
- `GET /listings/<id>` — detail (A)
- `GET /listings/new` — form (A)
- `POST /listings/create` — create (A)
- `GET /my-listings` — (A)
- `GET /uploads/<filename>` — serve an uploaded listing photo to signed-in users (A)
- `POST /listings/<id>/interested` — (C)
- `GET /my-records` — (C)
- `POST /records/<id>/handed-over` — (C)
- `POST /records/<id>/confirm` — (C)
- `POST /records/<id>/cancel` — (C)
- `GET /robots.txt` — crawler rules (B, `app/web/routes.py`)
- `GET /sitemap.xml` — public URL list (B, `app/web/routes.py`)
- Unknown routes — styled `not_found` page with HTTP 404 (B, `app/web/routes.py`)

- `GET /health` — plain-text status check (C, `app/web/routes.py`)

## Functions other people call (exact names)

- `app/db.py`: `get_connection()`, `create_tables()`
- `app/auth/service.py`: `get_current_user()` (row with `id`, `name`, `college_id`, or `None`), `sign_in_user(user_id)`, `sign_out_user()`, `authenticate_user(email, password)` (row or `None`), `register_user(form)` (`(user_id, '')` or `(None, error)`)
- `app/users/repository.py`: `get_all_users_for_college(college_id)`, `get_user_by_id(user_id)`, `get_user_by_email(email)`, `insert_user(name, email, college_id, password_hash)`
- `app/listings/service.py`: `get_listing(listing_id)`, `check_listing_form(form)`, `create_listing(form, owner)`, `check_listing_photo(photo)`, `save_listing_photo(photo)`
- `app/listings/cards.py`: `build_listing_cards(listings)`, `build_price_text(listing)`, `build_mode_options(selected)`, `build_filter_mode_options(selected)`, `build_filter_category_options(selected)`, `build_listing_photo(listing)`, `format_datetime(text)`, `get_icon_for_category(category)`
- `app/transactions/service.py`: `express_interest(listing_id, recipient, form)`, `mark_handed_over(record_id, user)`, `confirm_completion(record_id, user)`, `cancel_interest(record_id, user)`, `get_my_records(user_id)`
- `app/web/render.py`: `render(page_name, **tokens)`, `noindex_response(response)`

## Statuses

- **Listing:** `available`, `reserved`, `completed`
- **Record:** `interested`, `handed_over`, `completed`, `cancelled` (`interested` may become `handed_over` or `cancelled`; `handed_over` becomes `completed` when both sides confirm; `cancelled` and `completed` are final)

## Pages in `app/web/pages` and their `{{tokens}}`

- `header` (fragment): `current_user_name` (signed-in name plus logout form, or signed-out sign-in/create-account links), `error_message` (`render()` fills both)
- `home`: `page_title`, `page_description`, `canonical_url`
- `login`: `page_title`, `page_description`, `canonical_url`, `csrf_input`
- `signup`: `page_title`, `page_description`, `canonical_url`, `csrf_input`
- `discover`: `page_title`, `page_description`, `canonical_url`, `search_text`, `category_options`, `mode_options`, `listing_cards`, `discover_empty_message`
- `listing_detail`: `page_title`, `page_description`, `canonical_url`, `listing_icon`, `listing_title`, `listing_negotiable_badge`, `listing_status`, `listing_description`, `listing_category`, `listing_mode_text`, `listing_price_text`, `listing_deposit`, `listing_condition`, `listing_pickup_area`, `owner_name`, `availability_line`, `interest_section`
- `interest_form` (fragment): `csrf_input`, `listing_id`, `rent_fields`
- `listing_form`: `page_title`, `page_description`, `canonical_url`, `csrf_input`, `title_value`, `description_value`, `category_options`, `mode_options`, `price_value`, `rent_per_hour_value`, `deposit_value`, `condition_options`, `pickup_area_value`, `negotiable_label`, `negotiable_checked`, `available_from_value`, `available_to_value`
- `not_found`: `page_title`, `page_description`, `canonical_url`, `not_found_title`, `not_found_message`
- `my_listings`: `page_title`, `page_description`, `canonical_url`, `active_listings`, `reserved_listings`, `completed_listings`, `active_empty_message`, `reserved_empty_message`, `completed_empty_message`
- `my_records`: `page_title`, `page_description`, `canonical_url`, `owner_records`, `recipient_records`

Every full page has the standard skeleton and puts `{{header}}` first inside `<body>`. Pages hold tokens only: no loops or logic, except the small mode-field script in `app/web/pages/listing_form.html`. Each full page has one `<h1>`, `<h2>` for sections and `<h3>` only under those sections; link text describes its destination. Text tokens are escaped by the route; HTML tokens are built in Python with `escape()` on every user value.

## CSS classes (exact names)

`nav`, `nav-brand`, `nav-user`, `page`, `detail-box`, `card-grid`, `card`, `card-icon`, `listing-photo`, `card-title`, `card-meta`, `badge`, `badge-negotiable`, `badge-status`, `record-box`, `record-heading`, `form-box`, `form-row`, `search-row`, `inline-form`, `button`, `error-box`, `empty-message`, `footer`

## Checks and history

- Runtime gate for every step: `python -m tests.check_flow` → `ALL CHECKS PASSED`.
- `python tests/_doc_check.py` checks docs against the code; `python tests/_phase_check.py 7` is a **historical** snapshot of the 2026-12-20 cleanup and is no longer a hard gate once a step intentionally changes the old rules. When a new architecture makes those scripts inaccurate, update them in the step that introduces the change.
- `docs/CODE_MAP.md`, `docs/EXPLAIN.md` and `README.md` must stay accurate when files, routes or commands change.
- `docs/TO-DO-LIST.md` is the severity-ordered work queue; `docs/AI_LOG.md` is the dated change log.
