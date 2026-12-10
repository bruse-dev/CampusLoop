# EXPLAIN: one block per file
1. A1 : File Architecture created. Nothing much to comment on per file. .gitignore for all the sensitive files to be ignored. README includes an overview about the project. requirements.txt includes the basic modules required to run this project. app/ contains the actual project files.
HEAD

app/__init__.py
purpose: Creates the Flask app, sets its secret key, and registers routes from the web, auth, listings, and transactions modules.
called by: The Flask command (`flask --app app run --debug`) as the app entry point.
reads/writes: none
breaks if removed: The whole app fails to start and no routes are registered.

app/config.py
purpose: Defines shared settings and constants such as project paths, database path, secret key, demo college id, auth provider, and feature flags.
called by: app/__init__.py, app/db.py, app/auth/service.py, app/auth/routes.py, app/seed/run_seed.py
reads/writes: none
breaks if removed: App startup, database connection, auth configuration, and seeding break.

app/db.py
purpose: Opens the SQLite database connection and creates the colleges, users, listings, and transaction_records tables when asked.
called by: app/users/repository.py, app/colleges/repository.py, app/listings/repository.py, app/seed/run_seed.py
reads/writes: Reads/writes the SQLite database file at DATABASE_PATH; creates tables colleges, users, listings, transaction_records.
breaks if removed: All database reads/writes and table creation fail.

app/users/__init__.py
purpose: Marks the users folder as a Python package.
called by: Python package import system when importing app.users modules.
reads/writes: none
breaks if removed: Imports from app.users may fail as a package import.

app/users/repository.py
purpose: Runs SQL to read and insert rows in the users table.
called by: app/auth/service.py, app/auth/routes.py
reads/writes: Reads and writes the users table.
breaks if removed: Profile picker, login/signup user lookup, and any feature that loads users by id or college stops working.

app/colleges/__init__.py
purpose: Marks the colleges folder as a Python package.
called by: Python package import system when importing app.colleges modules.
reads/writes: none
breaks if removed: Imports from app.colleges may fail as a package import.

app/colleges/repository.py
purpose: Runs SQL to read a college row by id from the colleges table.
called by: app/auth/service.py, app/web/routes.py (per module comment)
reads/writes: Reads the colleges table.
breaks if removed: Code that looks up college details by id stops working.

app/listings/__init__.py
purpose: Marks the listings folder as a Python package.
called by: Python package import system when importing app.listings modules.
reads/writes: none
breaks if removed: Imports from app.listings may fail as a package import.

app/listings/repository.py
purpose: Runs SQL to fetch, insert, and update listing rows, including owner name joins from users.
called by: app/listings/service.py
reads/writes: Reads and writes the listings table; reads users table in joins.
breaks if removed: Discover, listing detail, my listings, listing creation, and listing status updates stop working.

app/listings/service.py
purpose: Provides listing business logic for fetching listings, validating listing form input, creating listings, and changing listing status.
called by: app/listings/routes.py, app/listings/cards.py
reads/writes: none directly (uses app/listings/repository.py for database access)
breaks if removed: Listing routes and listing display helpers that depend on listing rules/constants stop working.

app/listings/cards.py
purpose: Builds HTML fragments and display text for listing cards, prices, dates, icons, and form option lists.
called by: app/listings/routes.py
reads/writes: none
breaks if removed: Discover cards, listing detail display pieces, and listing form option/interest form rendering stop working.

app/listings/routes.py
purpose: Registers listing-related HTTP routes for discover, listing detail, new listing, create listing, and my listings.
called by: app/__init__.py (register_routes)
reads/writes: Reads request data and session user via auth/service; reads/writes listings through app/listings/service.py; renders pages via app/web/render.py.
breaks if removed: Discover, listing detail, listing creation, and my listings pages stop working.
=======
show_page.py
purpose: Prints a rendered page to the terminal so a developer can see which tokens a page still expects.
called by: Run directly from the command line (python show_page.py <page_name>).
reads/writes: Reads the named page through app.web.render.render; writes output to the terminal.
breaks if removed: Manual page-token inspection from the command line stops working.

app/web/__init__.py
purpose: Marks the app/web folder as a Python package.
called by: Python import system when app.web modules are imported.
reads/writes: none.
breaks if removed: Imports from app.web may fail depending on Python package handling.

app/web/render.py
purpose: Reads HTML page files and replaces {{tokens}} with values, including the shared header, current user name, and flashed error messages.
called by: app/web/routes.py and other feature routes.py files that render pages; show_page.py.
reads/writes: Reads HTML files from app/web/pages; reads current user via app.auth.service.get_current_user and flashed messages from Flask session.
breaks if removed: Every page that uses render() fails to display.

app/web/routes.py
purpose: Registers the home page route for the web app.
called by: app/__init__.py during app setup.
reads/writes: Reads the home page template through app.web.render.render; writes an HTTP response.
breaks if removed: The GET / home page stops working.

app/web/pages/header.html
purpose: Provides the shared navigation bar and error message area inserted at the top of full pages.
called by: app/web/render.py when a page contains the {{header}} token.
reads/writes: none.
breaks if removed: Pages that include {{header}} lose navigation and the flashed error display.

app/web/pages/home.html
purpose: Shows the CampusLoop landing page with a link to the profile picker.
called by: app/web/routes.py home_page() via render('home').
reads/writes: none.
breaks if removed: The home page (GET /) has no content to render.

app/web/pages/profile_picker.html
purpose: Shows the stand-in login page where a user picks a profile.
called by: The profile picker route (app/auth routes) via render('profile_picker').
reads/writes: none.
breaks if removed: The profile picker page cannot be displayed.

app/web/pages/discover.html
purpose: Shows the discover page with a search form and a grid of listing cards.
called by: The discover route (app/listings routes) via render('discover').
reads/writes: none.
breaks if removed: The discover listing page (GET /discover) cannot be displayed.

app/web/pages/listing_detail.html
purpose: Shows one listing's full details and the interest section.
called by: The listing detail route (app/listings routes) via render('listing_detail').
reads/writes: none.
breaks if removed: The listing detail page (GET /listings/<id>) cannot be displayed.

app/web/pages/interest_form.html
purpose: Provides the form fragment used to express interest in a listing.
called by: The listing detail route builds/inserts it as the interest_section token.
reads/writes: none.
breaks if removed: Users cannot submit the interest form on the listing detail page.

app/web/pages/listing_form.html
purpose: Shows the form for creating a new sell or rent listing.
called by: The new listing route (app/listings routes) via render('listing_form').
reads/writes: none.
breaks if removed: The create-listing page (GET /listings/new) cannot be displayed.

app/web/pages/my_listings.html
purpose: Shows the signed-in user's listings grouped into available, reserved, and completed sections.
called by: The my-listings route (app/listings routes) via render('my_listings').
reads/writes: none.
breaks if removed: The my listings page (GET /my-listings) cannot be displayed.

app/web/pages/my_records.html
purpose: Shows the signed-in user's transaction records as owner and as recipient.
called by: The my-records route (app/transactions routes) via render('my_records').
reads/writes: none.
breaks if removed: The my records page (GET /my-records) cannot be displayed.

app/web/pages/login.html
purpose: Shows the email and password login form.
called by: The login route (app/auth routes) via render('login').
reads/writes: none.
breaks if removed: The login page (GET /login) cannot be displayed.

app/web/pages/signup.html
purpose: Shows the account creation form for name, email, and password.
called by: The signup route (app/auth routes) via render('signup').
reads/writes: none.
breaks if removed: The signup page (GET /signup) cannot be displayed.

app/static/css/base.css
purpose: Defines base element styles, buttons, error boxes, and empty-message styling for the whole site.
called by: Every full HTML page in app/web/pages via a <link> tag.
reads/writes: none.
breaks if removed: All pages lose base typography, button, and error/empty-message styling.

app/static/css/layout.css
purpose: Defines layout styles for the navigation bar, page container, detail boxes, and footer.
called by: Every full HTML page in app/web/pages via a <link> tag.
reads/writes: none.
breaks if removed: All pages lose navigation, page spacing, and footer layout styling.

app/static/css/cards.css
purpose: Defines styles for listing card grids, cards, badges, and record boxes.
called by: Every full HTML page in app/web/pages via a <link> tag.
reads/writes: none.
breaks if removed: Discover, my listings, my records, and detail badge/card displays lose their card styling.

app/static/css/forms.css
purpose: Defines styles for form boxes, form rows, search rows, and inline forms.
called by: Every full HTML page in app/web/pages via a <link> tag.
reads/writes: none.
breaks if removed: All form and search layouts appear unstyled and harder to use.
 6b12d55 (B7)

app/auth/__init__.py
purpose: Marks the app/auth folder as a Python package.
called by: Python import system when app.auth modules are imported.
reads/writes: none
breaks if removed: Imports from app.auth may fail as package imports.

app/auth/base.py
purpose: Defines the AuthProvider base class with the sign-in method shape used by auth implementations.
called by: app/auth/local_auth.py and app/auth/password_auth.py (inheritance); auth design referenced by app/auth/service.py.
reads/writes: none
breaks if removed: Auth provider classes cannot inherit the shared base and auth implementation imports fail.

app/auth/local_auth.py
purpose: Implements ProfilePickerAuth to store and read the signed-in user id in the Flask session.
called by: app/auth/service.py (get_auth_provider when AUTH_PROVIDER is profile_picker).
reads/writes: Reads/writes Flask session key user_id.
breaks if removed: Profile-picker sign-in, current-user lookup, and logout fail in profile_picker mode.

app/auth/password_auth.py
purpose: Implements PasswordAuth to store and read the signed-in user id in the Flask session for password mode.
called by: app/auth/service.py (get_auth_provider when AUTH_PROVIDER is password).
reads/writes: Reads/writes Flask session key user_id.
breaks if removed: Password-mode sign-in, current-user lookup, and logout fail when AUTH_PROVIDER is password.

app/auth/service.py
purpose: Provides auth helpers for choosing the auth provider, getting the current user, signing in/out, listing profiles, and validating password signup/login.
called by: app/auth/routes.py, app/web/render.py, and feature routes that check the signed-in user.
reads/writes: Reads config (AUTH_PROVIDER, DEMO_COLLEGE_ID); reads users table via app/users/repository.py; inserts users table rows on signup; reads/writes Flask session through the selected auth provider.
breaks if removed: Sign-in/profile picker/password login/signup/logout and current-user header checks stop working.

app/auth/routes.py
purpose: Registers profile-picker, login, signup, and logout routes and guards profile routes when not in profile_picker mode.
called by: app/__init__.py (register_routes).
reads/writes: Reads request forms and AUTH_PROVIDER; reads users/profiles via app/auth/service.py and app/users/repository.py; writes Flask session via auth service; renders pages via app/web/render.py.
breaks if removed: /profiles, /profiles/choose, /login, /signup, and /logout stop working.

app/transactions/__init__.py
purpose: Marks the app/transactions folder as a Python package.
called by: Python import system when app.transactions modules are imported.
reads/writes: none
breaks if removed: Imports from app.transactions may fail as package imports.

app/transactions/cards.py
purpose: Builds HTML strings for transaction record boxes and action buttons on the My records page.
called by: app/transactions/routes.py.
reads/writes: none (reads values from record rows passed in).
breaks if removed: My records page cannot show record details or handover/confirm buttons.

app/transactions/repository.py
purpose: Runs SQL to insert, fetch, and update transaction_records rows, including joined owner/recipient/listing details.
called by: app/transactions/service.py.
reads/writes: Reads/writes transaction_records table; reads listings and users tables in joins.
breaks if removed: Interest creation, My records display, handover, and confirmation cannot read or update transaction data.

app/transactions/routes.py
purpose: Registers transaction routes for expressing interest, viewing My records, marking handed over, and confirming completion.
called by: app/__init__.py (register_routes).
reads/writes: Reads request forms and current user via app/auth/service.py; reads/writes transaction/listing data via app/transactions/service.py; renders pages via app/web/render.py.
breaks if removed: Interest submission, My records page, and handover/confirmation actions stop working.

app/transactions/service.py
purpose: Contains transaction business rules for creating interest records, loading My records, marking handover, and confirming completion.
called by: app/transactions/routes.py.
reads/writes: Reads listings via app/listings/service.py; reads/writes transaction_records via app/transactions/repository.py; updates listing status via app/listings/service.py.
breaks if removed: Interest validation/creation, record listing, handover, and completion flows stop working.

app/seed/__init__.py
purpose: Marks the app/seed folder as a Python package.
called by: Python import system when app.seed modules are imported.
reads/writes: none
breaks if removed: Imports from app.seed may fail as package imports.

app/seed/colleges.py
purpose: Inserts the three fixed demo college rows used by the seed script.
called by: app/seed/run_seed.py.
reads/writes: Writes colleges table rows.
breaks if removed: Seeding fails to create demo colleges.

app/seed/listings.py
purpose: Inserts the six fixed demo listing rows used by the seed script.
called by: app/seed/run_seed.py.
reads/writes: Writes listings table rows.
breaks if removed: Seeding fails to create demo listings.

app/seed/run_seed.py
purpose: Rebuilds the demo database file, creates tables, and inserts fixed colleges, users, and listings.
called by: Run directly as python -m app.seed.run_seed; imported/called by check_flow.py.
reads/writes: Deletes DATABASE_PATH file if present; creates tables and writes colleges, users, and listings tables in the SQLite database.
breaks if removed: Demo database reset/seed command and check_flow.py setup stop working.

app/seed/users.py
purpose: Inserts the five fixed demo users with hashed passwords for the seed script.
called by: app/seed/run_seed.py.
reads/writes: Writes users table rows.
breaks if removed: Seeding fails to create demo users and demo login accounts.

check_flow.py
purpose: Runs an end-to-end scripted check of signup/login, discover, interest, handover, and confirmation flows using Flask test clients.
called by: Run directly with python check_flow.py.
reads/writes: Reseeds the SQLite database through run_seed(); reads app responses and prints PASS/FAIL results to terminal.
breaks if removed: The automated end-to-end flow check is unavailable.
