# EXPLAIN: one block per file

app/__init__.py
purpose: Creates the Flask app, rejects an unknown `AUTH_PROVIDER` at startup, and registers the four route modules.
called by: Flask through `flask --app app run --debug`.
reads/writes: Reads `SECRET_KEY` and auth validation; registers routes on the app object.
breaks if removed: The app cannot start and no routes exist.

app/config.py
purpose: Holds shared paths, the demo college id, the profile-picker auth mode, and the development secret key.
called by: `app/__init__.py`, `app/db.py`, `app/auth/service.py`, `app/seed/run_seed.py`.
reads/writes: Defines constants only.
breaks if removed: Startup, database access, auth, and seeding lose their settings.

app/db.py
purpose: Opens SQLite connections with foreign keys and a busy timeout, and creates the four tables.
called by: All repositories and `app/seed/run_seed.py`.
reads/writes: Reads `DATABASE_PATH`; writes the `colleges`, `users`, `listings`, and `transaction_records` tables.
breaks if removed: All database reads and writes fail.

app/auth/__init__.py
purpose: Marks the auth folder as a Python package.
called by: Python package imports.
reads/writes: None.
breaks if removed: `app.auth` imports may fail.

app/auth/base.py
purpose: Defines the `AuthProvider` shape for reading, setting, and clearing the signed-in user id.
called by: `app/auth/local_auth.py` by inheritance.
reads/writes: None.
breaks if removed: `ProfilePickerAuth` cannot inherit the shared sign-in and sign-out contract.

app/auth/local_auth.py
purpose: Implements `ProfilePickerAuth` sign-in, sign-out, and current-user lookup using the Flask session.
called by: `app/auth/service.py`.
reads/writes: Reads and writes the session key `user_id`; removes it on sign-out.
breaks if removed: Profile-picker sign-in, sign-out, and current-user lookup fail.

app/auth/service.py
purpose: Selects the only valid auth provider and exposes current-user, sign-in, sign-out, and profile-list helpers.
called by: `app/auth/routes.py`, `app/web/render.py`, and every guarded route module.
reads/writes: Reads config and users; writes and clears the session through `ProfilePickerAuth`.
breaks if removed: Sign-in, sign-out, header state, and all route guards fail.

app/auth/routes.py
purpose: Registers the profile picker, signed-in profile choice, and sign-out routes.
called by: `app/__init__.py`.
reads/writes: Reads forms and users; writes and clears the session; renders `profile_picker`.
breaks if removed: `/profiles`, `/profiles/choose`, and `/profiles/logout` stop working.

app/colleges/__init__.py
purpose: Marks the colleges folder as a Python package.
called by: Python package imports.
reads/writes: None.
breaks if removed: `app.colleges` imports may fail.

app/users/__init__.py
purpose: Marks the users folder as a Python package.
called by: Python package imports.
reads/writes: None.
breaks if removed: `app.users` imports may fail.

app/users/repository.py
purpose: Reads demo users for the picker, current-user lookup, and record display.
called by: `app/auth/service.py`, `app/transactions/service.py`.
reads/writes: Reads the `users` table.
breaks if removed: Pickers, guards, and record display lose user names and emails.

app/listings/__init__.py
purpose: Marks the listings folder as a Python package.
called by: Python package imports.
reads/writes: None.
breaks if removed: `app.listings` imports may fail.

app/listings/repository.py
purpose: Runs listing queries, inserts new listings, and exposes guarded status writes for atomic flows.
called by: `app/listings/service.py`, `app/transactions/repository.py`.
reads/writes: Reads and writes the `listings` table; reads `users` to attach owner names.
breaks if removed: Discover, detail, creation, and reservation/completion updates fail.

app/listings/service.py
purpose: Provides listing reads, validation, creation, datetime checks, and write helpers for transaction flows.
called by: `app/listings/routes.py`, `app/transactions/service.py`, `app/transactions/repository.py`.
reads/writes: Reads forms and calls the listings repository.
breaks if removed: Listing pages, validation, and guarded transaction updates fail.

app/listings/cards.py
purpose: Builds listing cards, prices, dates, statuses, icons, badges, and form option HTML.
called by: `app/listings/routes.py`.
reads/writes: Reads listing rows and constants; writes HTML strings with escaped user values.
breaks if removed: Discover, detail, and listing form display helpers disappear.

app/listings/routes.py
purpose: Registers discover, detail, new-listing, create-listing, and my-listings routes.
called by: `app/__init__.py`.
reads/writes: Reads requests and session user; writes listings through the service; renders pages.
breaks if removed: All listing pages and actions stop working.

app/transactions/__init__.py
purpose: Marks the transactions folder as a Python package.
called by: Python package imports.
reads/writes: None.
breaks if removed: `app.transactions` imports may fail.

app/transactions/repository.py
purpose: Runs SQL on `transaction_records` and calls listing service helpers for guarded status changes.
called by: `app/transactions/service.py`.
reads/writes: Reads and writes `transaction_records`; delegates listing writes through `app/listings/service.py`.
breaks if removed: Interest, handover, and completion cannot be stored.

app/transactions/service.py
purpose: Applies interest rules, hourly rent pricing, record display enrichment, and completion rules.
called by: `app/transactions/routes.py`.
reads/writes: Reads listings and users through owning-module APIs; writes records through the transactions repository.
breaks if removed: Interest, rent calculation, record pages, handover, and confirmation fail.

app/transactions/cards.py
purpose: Builds record box HTML and the handover/confirm action buttons.
called by: `app/transactions/routes.py`.
reads/writes: Reads record dictionaries; writes escaped HTML strings.
breaks if removed: My records loses details and action buttons.

app/transactions/routes.py
purpose: Registers interest, my-records, handover, and confirmation routes.
called by: `app/__init__.py`.
reads/writes: Reads requests and session user; writes records through the service; renders pages.
breaks if removed: Transaction pages and actions stop working.

app/seed/__init__.py
purpose: Marks the seed folder as a Python package.
called by: Python package imports.
reads/writes: None.
breaks if removed: `app.seed` imports may fail.

app/seed/colleges.py
purpose: Inserts the three demo colleges.
called by: `app/seed/run_seed.py`.
reads/writes: Writes the `colleges` table.
breaks if removed: Seeding creates no colleges.

app/seed/users.py
purpose: Inserts the five demo users for the profile picker.
called by: `app/seed/run_seed.py`.
reads/writes: Writes the `users` table.
breaks if removed: Seeding creates no demo profiles.

app/seed/listings.py
purpose: Inserts the six demo listings with hourly rent rates.
called by: `app/seed/run_seed.py`.
reads/writes: Writes the `listings` table.
breaks if removed: Seeding creates no demo listings.

app/seed/run_seed.py
purpose: Deletes and rebuilds the demo database.
called by: The developer and `check_flow.py`.
reads/writes: Deletes `campusloop.db`; writes all four tables through the seed modules.
breaks if removed: The demo database cannot be reset.

app/web/__init__.py
purpose: Marks the web folder as a Python package.
called by: Python package imports.
reads/writes: None.
breaks if removed: `app.web` imports may fail.

app/web/render.py
purpose: Reads HTML pages and fills tokens in a single safe pass, including header, signed-in logout form, CSRF, and flash values.
called by: Every route module and `show_page.py`.
reads/writes: Reads HTML files, session, flash messages, and the current user.
breaks if removed: No page can render.

app/web/routes.py
purpose: Registers the home route, `/robots.txt`, `/sitemap.xml`, and the styled global 404 handler.
called by: `app/__init__.py`.
reads/writes: Reads the home and not_found pages through `render()` and builds plain text and XML crawler responses.
breaks if removed: `GET /`, crawler files, and the styled 404 page stop working.

app/web/pages/header.html
purpose: Shows navigation, the signed-in state with logout form or signed-out text, and flashed errors.
called by: `render()` when a page contains `{{header}}`.
reads/writes: None.
breaks if removed: Pages lose navigation, auth state display, and error display.

app/web/pages/home.html
purpose: Shows the landing page and the profile-picker call to action.
called by: `app/web/routes.py`.
reads/writes: None.
breaks if removed: The home page has no content.

app/web/pages/profile_picker.html
purpose: Shows profile buttons generated by `app/auth/routes.py`.
called by: The profile-picker route.
reads/writes: None.
breaks if removed: Users cannot choose a profile.

app/web/pages/discover.html
purpose: Shows the search form, same-college cards, and the other-college section.
called by: The discover route.
reads/writes: None.
breaks if removed: Discover cannot display listings.

app/web/pages/listing_detail.html
purpose: Shows one listing's details and the interest section.
called by: The listing detail route.
reads/writes: None.
breaks if removed: Listing detail cannot display.

app/web/pages/interest_form.html
purpose: Provides the rent/buy interest form fragment.
called by: `build_interest_section()` in `app/listings/routes.py`.
reads/writes: None.
breaks if removed: Users cannot submit interest.

app/web/pages/listing_form.html
purpose: Shows the listing creation form with placeholders and preserved values.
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

app/static/css/base.css
purpose: Defines base typography, buttons, errors, empty states, and keyboard focus styles.
called by: Every full page.
reads/writes: None.
breaks if removed: Pages lose base styling and focus cues.

app/static/css/layout.css
purpose: Defines navigation, page, detail-box, and footer layout.
called by: Every full page.
reads/writes: None.
breaks if removed: Page layout collapses.

app/static/css/cards.css
purpose: Defines card grids, listing cards, badges, and record boxes.
called by: Every full page.
reads/writes: None.
breaks if removed: Cards and record boxes lose styling.

app/static/css/forms.css
purpose: Defines form, search, and inline-form layouts.
called by: Every full page.
reads/writes: None.
breaks if removed: Forms and search rows lose styling.

show_page.py
purpose: Prints a rendered page so remaining tokens are visible.
called by: The developer from the command line.
reads/writes: Reads a page through `render()`; writes UTF-8 text to the terminal.
breaks if removed: Manual token inspection is unavailable.

check_flow.py
purpose: Reseeds the database and checks the profile-picker flow plus negative/security cases.
called by: The developer with `python check_flow.py`.
reads/writes: Reseeds `campusloop.db`; reads Flask test-client responses; prints PASS/FAIL.
breaks if removed: The automated end-to-end check is unavailable.
