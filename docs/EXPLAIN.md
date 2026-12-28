# EXPLAIN: one block per file

app/__init__.py
purpose: Creates the Flask app, sets secure session cookie flags and the photo upload size cap, creates tables on startup, and registers the four route modules.
called by: Flask through `app:app` (Gunicorn) or `flask --app app run --debug`.
reads/writes: Reads `SECRET_KEY`, `SESSION_COOKIE_SECURE` and `MAX_PHOTO_BYTES`; calls `create_tables()`; registers routes on the app object.
breaks if removed: The app cannot start, tables are not ensured, and no routes exist.

app/config.py
purpose: Reads environment-based settings, photo upload folder/limit, and requires `SECRET_KEY` in production.
called by: `app/__init__.py`, `app/db.py`, `app/auth/service.py`, `app/seed/run_seed.py`, `app/listings/service.py`, `app/listings/routes.py`.
reads/writes: Reads `SECRET_KEY`, `DATABASE_PATH`, `UPLOAD_FOLDER`, `SESSION_COOKIE_SECURE`, `RENDER` and `FLASK_ENV`; defines `MAX_PHOTO_BYTES` and constants only.
breaks if removed: Startup, database access, uploads, auth, and seeding lose their settings.

app/db.py
purpose: Opens SQLite connections with foreign keys and a busy timeout, and creates the four tables without wiping data (including optional interest `message` on `transaction_records` and `photo_filename` on `listings`).
called by: `app/__init__.py` at startup, all repositories, and `app/seed/run_seed.py`.
reads/writes: Reads `DATABASE_PATH`; creates the data folder if needed; reads and writes the `colleges`, `users`, `listings`, and `transaction_records` tables.
breaks if removed: All database reads and writes fail.

app/auth/__init__.py
purpose: Marks the auth folder as a Python package.
called by: Python package imports.
reads/writes: None.
breaks if removed: `app.auth` imports may fail.

app/auth/service.py
purpose: Provides password authentication, registration, sign-in/sign-out helpers and the current user.
called by: `app/auth/routes.py`, `app/web/render.py`, and every guarded route module.
reads/writes: Reads and clears the session; reads and inserts users through the users repository.
breaks if removed: Sign-in, sign-up, sign-out, header state, and all route guards fail.

app/auth/routes.py
purpose: Registers `/login`, `/signup`, and `/logout` with CSRF checks and redirects.
called by: `app/__init__.py`.
reads/writes: Reads forms and users; writes and clears the session; renders `login` and `signup`.
breaks if removed: Password sign-in, registration, and logout stop working.

app/users/__init__.py
purpose: Marks the users folder as a Python package.
called by: Python package imports.
reads/writes: None.
breaks if removed: `app.users` imports may fail.

app/users/repository.py
purpose: Reads users by id or email, lists users by college, and inserts new accounts.
called by: `app/auth/service.py`, `app/transactions/service.py`.
reads/writes: Reads and inserts rows in the `users` table.
breaks if removed: Authentication, guards, and record display lose user names and emails.

app/listings/__init__.py
purpose: Marks the listings folder as a Python package.
called by: Python package imports.
reads/writes: None.
breaks if removed: `app.listings` imports may fail.

app/listings/repository.py
purpose: Runs listing queries (including category/mode filters on discover), inserts new listings with optional `photo_filename`, and exposes guarded status writes.
called by: `app/listings/routes.py`, `app/listings/service.py`.
reads/writes: Reads and writes the `listings` table; reads `users` to attach owner names.
breaks if removed: Discover, detail, creation, and reservation/completion updates fail.

app/listings/service.py
purpose: Provides listing reads, validation, creation, photo size/signature validation and saving into `UPLOAD_FOLDER`, datetime checks, and write helpers for transaction flows.
called by: `app/listings/routes.py`, `app/transactions/service.py`, `app/transactions/repository.py`.
reads/writes: Reads forms and calls the listings repository.
breaks if removed: Listing pages, validation, and guarded transaction updates fail.

app/listings/cards.py
purpose: Builds listing cards, prices, dates, statuses, category icons or uploaded photo images, badges, and listing/filter form option HTML.
called by: `app/listings/routes.py`.
reads/writes: Reads listing rows and constants; writes HTML strings with escaped user values.
breaks if removed: Discover, detail, and listing form display helpers disappear.

app/listings/routes.py
purpose: Registers discover, detail, new-listing, create-listing (with optional photo upload), `/uploads/<filename>` photo serving, and my-listings routes.
called by: `app/__init__.py`.
reads/writes: Reads requests and session user; reads and writes listings through repository and service; renders pages.
breaks if removed: All listing pages and actions stop working.

app/transactions/__init__.py
purpose: Marks the transactions folder as a Python package.
called by: Python package imports.
reads/writes: None.
breaks if removed: `app.transactions` imports may fail.

app/transactions/repository.py
purpose: Runs SQL on `transaction_records` (including optional interest `message`) and calls listing service helpers for guarded status changes, including cancellation.
called by: `app/transactions/service.py`.
reads/writes: Reads and writes `transaction_records`; makes cancelled reservations available again; delegates listing writes through `app/listings/service.py`.
breaks if removed: Interest, cancel, handover, and completion cannot be stored.

app/transactions/service.py
purpose: Applies interest rules (quantity, rent window, optional message length up to 300 characters), hourly rent pricing, record display enrichment, cancel, and completion rules.
called by: `app/transactions/routes.py`.
reads/writes: Reads listings and users through owning-module APIs; writes records through the transactions repository.
breaks if removed: Interest, rent calculation, record pages, cancel, handover, and confirmation fail.

app/transactions/cards.py
purpose: Builds record box HTML (with escaped optional interest message) and the handover/confirm/cancel action buttons.
called by: `app/transactions/routes.py`.
reads/writes: Reads record dictionaries; writes escaped HTML strings.
breaks if removed: My records loses details and action buttons.

app/transactions/routes.py
purpose: Registers interest, my-records, handover, confirmation and cancel routes.
called by: `app/__init__.py`.
reads/writes: Reads requests and session user; writes records through the service; renders pages.
breaks if removed: Transaction pages and actions stop working.

app/seed/__init__.py
purpose: Marks the seed folder as a Python package.
called by: Python package imports.
reads/writes: None.
breaks if removed: `app.seed` imports may fail.

app/seed/run_seed.py
purpose: Manually resets and rebuilds the demo database with demo colleges, users (password `campus123`), and listings; never runs automatically at app startup.
called by: The developer with `python -m app.seed.run_seed` and by `tests/check_flow.py`.
reads/writes: Deletes the SQLite file at `DATABASE_PATH` (default `data/campusloop.db`) and writes the `colleges`, `users`, and `listings` tables.
breaks if removed: The demo database cannot be reset.

app/web/__init__.py
purpose: Marks the web folder as a Python package.
called by: Python package imports.
reads/writes: None.
breaks if removed: `app.web` imports may fail.

app/web/render.py
purpose: Reads HTML pages and fills tokens in a single safe pass, including header, signed-in logout form, CSRF, and flash values.
called by: Every route module and `tests/show_page.py`.
reads/writes: Reads HTML files, session, flash messages, and the current user.
breaks if removed: No page can render.

app/web/routes.py
purpose: Registers the home route, `/health` (plain-text `ok` for Render health checks), `/robots.txt` (disallows `/uploads/`), `/sitemap.xml`, the styled global 404 handler, and the 413 too-large handler.
called by: `app/__init__.py`.
reads/writes: Reads the home and not_found pages through `render()` and builds the health, plain text, XML crawler and error responses.
breaks if removed: `GET /`, `/health`, crawler files, and styled error pages stop working.

app/web/pages/header.html
purpose: Shows navigation, the signed-in state with logout form or signed-out auth links, and flashed errors.
called by: `render()` when a page contains `{{header}}`.
reads/writes: None.
breaks if removed: Pages lose navigation, auth state display, and error display.

app/web/pages/home.html
purpose: Shows the landing page and sign-in/create-account calls to action.
called by: `app/web/routes.py`.
reads/writes: None.
breaks if removed: The home page has no content.

app/web/pages/login.html
purpose: Shows the college email and password sign-in form.
called by: `app/auth/routes.py` through `render('login')`.
reads/writes: None.
breaks if removed: Users cannot open the sign-in form.

app/web/pages/signup.html
purpose: Shows the name, email and password registration form.
called by: `app/auth/routes.py` through `render('signup')`.
reads/writes: None.
breaks if removed: Users cannot open the registration form.

app/web/pages/discover.html
purpose: Shows the search/category/mode filter form and listing cards for the signed-in student's college.
called by: The discover route.
reads/writes: None.
breaks if removed: Discover cannot display listings.

app/web/pages/listing_detail.html
purpose: Shows one listing's details, the public-meetup/no-payment safety note, and the interest section.
called by: The listing detail route.
reads/writes: None.
breaks if removed: Listing detail cannot display.

app/web/pages/interest_form.html
purpose: Provides the rent/buy interest form fragment with a safety note and optional message field.
called by: `build_interest_section()` in `app/listings/routes.py`.
reads/writes: None.
breaks if removed: Users cannot submit interest.

app/web/pages/listing_form.html
purpose: Shows the multipart listing creation form (including optional photo upload) with placeholders and preserved values.
called by: The new-listing route.
reads/writes: None.
breaks if removed: Users cannot create listings.

app/web/pages/my_listings.html
purpose: Shows owned listings grouped by available, reserved, and completed.
called by: The my-listings route.
reads/writes: None.
breaks if removed: Users cannot review their listings.

app/web/pages/my_records.html
purpose: Shows transaction records grouped by owner and recipient roles.
called by: The my-records route.
reads/writes: None.
breaks if removed: Users cannot review records.

app/web/pages/not_found.html
purpose: Shows a simple not-found message when a listing is missing or invalid.
called by: The listing detail route when the id is invalid or missing.
reads/writes: None.
breaks if removed: Missing listings cannot show a friendly 404 page.

app/static/css/style.css
purpose: Defines base, layout, card, and form styles for every page.
called by: Every full page.
reads/writes: None.
breaks if removed: Pages lose their styling.

tests/show_page.py
purpose: Prints a rendered page so remaining tokens are visible.
called by: The developer from the command line.
reads/writes: Reads a page through `render()`; writes UTF-8 text to the terminal.
breaks if removed: Manual token inspection is unavailable.

tests/check_flow.py
purpose: Reseeds the database and checks the profile-picker flow plus negative/security cases.
called by: The developer with `python -m tests.check_flow`.
reads/writes: Reseeds `data/campusloop.db`; reads Flask test-client responses; prints PASS/FAIL.
breaks if removed: The automated end-to-end check is unavailable.
