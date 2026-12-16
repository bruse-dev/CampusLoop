# Code map

- `app/__init__.py`: Creates the Flask app, validates `AUTH_PROVIDER`, and registers all route modules.
- `app/config.py`: Holds paths, the demo college id, the profile-picker auth mode, and the development secret key.
- `app/db.py`: Opens SQLite connections with foreign keys and a busy timeout, and creates the four tables.
- `app/auth/`: Profile-picker session auth, sign-in/sign-out helpers, and the `/profiles` / `/profiles/choose` / `/profiles/logout` routes.
- `app/colleges/`: Package marker only; no college repository is needed by the active flows.
- `app/users/repository.py`: Reads demo users for the picker and current-user lookup.
- `app/listings/`: Listing SQL, validation, creation, card/display helpers, and listing routes.
- `app/transactions/`: Interest records, guarded status updates, display helpers, and transaction routes.
- `app/web/`: Page rendering, shared CSRF/numeric helpers, current-user header state with logout form, and the home route.
- `app/web/pages/`: Plain HTML pages and fragments with `{{tokens}}` only.
- `app/static/css/`: Hand-written CSS for layout, cards, forms, and base styles.
- `app/seed/`: Rebuilds the database with three colleges, five users, and six listings.
- `check_flow.py`: End-to-end profile-picker flow and negative/security checks.
- `show_page.py`: Prints a rendered page to inspect its remaining tokens.
