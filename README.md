# CampusLoop

Campus marketplace for student accounts with password sign-in. It records agreements only; no payments happen in the app.

## Run locally

1. `pip install -r requirements.txt`
2. `python -m app.seed.run_seed`
3. `flask --app app run --debug`

`app` calls `create_tables()` on startup, which creates missing tables without deleting rows. Open http://127.0.0.1:5000 and sign in at `/login` or create an account at `/signup`. Seeded demo accounts are `aarav@collegea.example` through `rohan@collegea.example` with password `campus123`; reseed without them or remove them before public use.

## Production server (Gunicorn)

Render starts the app with Gunicorn (Linux):

```
gunicorn app:app --bind 0.0.0.0:$PORT --workers 2
```

The WSGI entry point is `app:app` (the Flask `app` object in `app/__init__.py`). `$PORT` is supplied by Render. Gunicorn is used on Render/Linux; use `flask --app app run --debug` for local development on Windows.

## Configuration

All environment values have safe local defaults; never commit a `.env` file or database file.

- `SECRET_KEY` — Flask session signing key. Required when `RENDER=true` or `FLASK_ENV=production` (startup fails loudly if unset); local default is `campusloop-demo-secret`.
- `DATABASE_PATH` — SQLite file path; defaults to `data/campusloop.db` locally and `/data/campusloop.db` on Render.
- `UPLOAD_FOLDER` — folder for optional listing photos; defaults to `data/uploads` locally (gitignored) and `/data/uploads` on Render. Photos must be JPG, PNG, GIF or WebP and at most 2 MB (`MAX_PHOTO_BYTES`), validated by file signature and stored under random names.
- `SESSION_COOKIE_SECURE` — `true`/`1`/`yes`/`on` requires HTTPS cookies; defaults to `true` in production and `false` locally. `SESSION_COOKIE_HTTPONLY=True` and `SESSION_COOKIE_SAMESITE=Lax` are always set.
- `RENDER` / `FLASK_ENV` — Render sets `RENDER=true`; setting `RENDER=true` or `FLASK_ENV=production` turns on production mode (enforces `SECRET_KEY` and secure cookies by default).
- `PORT` — port provided by Render for the Gunicorn `--bind 0.0.0.0:$PORT` start command (not read by the Python app itself).

## Database seed and reset

- Startup only runs `create_tables()` (`CREATE TABLE IF NOT EXISTS`). It never wipes data and never alters an existing table.
- Manual reset: run `python -m app.seed.run_seed`. It deletes the database file at `DATABASE_PATH` and rebuilds the demo colleges (3), users (5, password `campus123`) and listings (6). This command is for local/demo use only and is never run automatically on startup.
- Schema upgrades: because existing tables are not altered, a local database created before the `message` (D9) or `photo_filename` (D10) columns were added needs one `python -m app.seed.run_seed` reset (this wipes local rows). Fresh Render databases create the current schema on first startup.

## Health check

`GET /health` returns HTTP 200 with plain text `ok` and exposes no secrets or user data. Render uses `healthCheckPath: /health` in `render.yaml` to verify the service is up.

## Deploy on Render

`render.yaml` is a Blueprint for a Python web service. To deploy:

1. In Render, choose **New → Blueprint** and select this repository (`render.yaml` is detected automatically).
2. Render sets `SECRET_KEY` via `generateValue: true`, `SESSION_COOKIE_SECURE=true`, `DATABASE_PATH=/data/campusloop.db`, `UPLOAD_FOLDER=/data/uploads`, `PYTHON_VERSION=3.12.8`, the Gunicorn start command and `healthCheckPath: /health`.
3. The 1 GB persistent disk `campusloop-data` is mounted at `/data`, so both the SQLite database and uploaded photos survive restarts and redeploys. Keep `DATABASE_PATH` and `UPLOAD_FOLDER` on `/data`; Render's container filesystem outside the disk is ephemeral.
4. On first deploy, tables are created automatically. To load demo data, run `python -m app.seed.run_seed` once in the Render shell (do not run it on later deploys unless you intend to wipe the database).

## Behavior

- Sign-in uses Werkzeug-hashed passwords stored in `users.password_hash`; session is cleared on sign-in and sign-out. Every state-changing POST requires a CSRF token.
- Discover lists available listings from the signed-in student's college and supports `?search=`, `?category=` and `?mode=sell|rent` filters.
- Owners can optionally attach one photo (JPG/PNG/GIF/WebP, max 2 MB) when creating a listing; photos are served at `/uploads/<filename>` to signed-in users only.
- Listing detail and the interest form show a campus-safety note (meet in public, no in-app payment).
- An interest request records quantity, rent window for rentals, and an optional message (up to 300 characters, escaped on display). Either participant can cancel an `interested` record, which makes the reserved listing available again.
- Handover (`interested` → `handed_over`) is marked by the owner; completion (`handed_over` → `completed`) happens only when both owner and recipient confirm.

## Known limits

- **Single instance / SQLite:** one SQLite file on one persistent disk; run one web service instance (or scale workers carefully on the same machine), not multiple Render instances sharing SQLite over a network filesystem.
- **Demo college for new signups:** `/signup` assigns every new account to `DEMO_COLLEGE_ID` (college `1`). Multi-college onboarding and admin college management are not built.
- **Demo accounts and password changes:** seeded demo users have the shared password `campus123`, and there is no password-change or password-reset flow yet. Remove demo accounts before public use.
- **No payments, chat or moderation:** CampusLoop records agreements only — no in-app payments, live chat, ratings, seller verification or admin moderation. Participant email addresses are shown on record boxes so the two sides can arrange handover.
- **No automatic migrations:** `create_tables()` never alters existing tables; applying schema changes to a live persistent database requires a manual SQLite migration plan (or a deliberate reset while still in demo use).
- **Local-disk photo storage:** uploaded photos live in `UPLOAD_FOLDER` on the persistent disk rather than object storage; deleting a listing's rows does not remove its photo file.

## Check

Run `python -m tests.check_flow` to test the app, `python tests/_doc_check.py` to confirm these notes still match the code, and `python tests/_phase_check.py 7` to confirm the cleanup checks. This reseeds the local demo database and exercises sign-in, search/filters, interest and messages, photo upload, handover, confirmation, cancellation, and validation cases.

`.github/workflows/checks.yml` runs those three commands on every push and pull request using Python 3.12 and `requirements.txt`.
