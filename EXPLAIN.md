# EXPLAIN: one block per file
1. A1 : File Architecture created. Nothing much to comment on per file. .gitignore for all the sensitive files to be ignored. README includes an overview about the project. requirements.txt includes the basic modules required to run this project. app/ contains the actual project files.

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
