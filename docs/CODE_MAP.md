# Code map

- `app/__init__.py`: Creates the Flask app and registers all route modules.
- `app/config.py`: Reads env-based secret key, database path and cookie security flag; requires `SECRET_KEY` in production.
- `app/db.py`: Opens SQLite connections with foreign keys and a busy timeout, and creates the four tables.
- `app/auth/`: Profile-picker session auth, sign-in/sign-out helpers, and the `/profiles` / `/profiles/choose` / `/profiles/logout` routes.
- `app/users/repository.py`: Reads demo users for the picker and current-user lookup.
- `app/listings/`: Listing SQL, validation, creation, card/display helpers, and listing routes.
- `app/transactions/`: Interest records, guarded status updates, display helpers, and transaction routes.
- `app/web/`: Page rendering, shared CSRF/numeric helpers, current-user header state with logout form, `/`, `/health`, crawler files, and the 404 handler.
- `app/web/pages/`: Plain HTML pages and fragments with `{{tokens}}` only.
- `app/static/css/`: One hand-written stylesheet (`style.css`) for base, layout, card and form styles.
- `app/seed/`: Rebuilds the database with three colleges, five users, and six listings.
- `docs/`: Project rules, history, code map, file explainer, and the to-do list.
- `tests/`: End-to-end flow check, documentation check, cleanup phase check, and page token viewer.
- `render.yaml`: Render Blueprint for the Gunicorn web service, environment variables, health check and persistent disk.
- `requirements.txt`: Pinned runtime dependencies (Flask and Gunicorn).
- `data/`: Local SQLite database files (`campusloop.db` and `warmup.db`).
- `tests/check_flow.py`: End-to-end profile-picker flow and negative/security checks.
- `tests/show_page.py`: Prints a rendered page to inspect its remaining tokens.
