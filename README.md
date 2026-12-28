# CampusLoop

Campus marketplace for student accounts with password sign-in. It records agreements only; no payments happen in the app.

## Run

1. `pip install -r requirements.txt`
2. `python -m app.seed.run_seed`
3. `flask --app app run --debug`

`app` creates missing tables on startup. Running `python -m app.seed.run_seed` resets the database to the demo colleges, users and listings.

Open http://127.0.0.1:5000 and sign in at `/login` or create an account at `/signup`. Seeded demo accounts are `aarav@collegea.example` through `rohan@collegea.example` with password `campus123`; change or remove them before public use.

## Configuration

All environment values have safe local defaults; never commit a `.env` file or database file.

- `SECRET_KEY` — Flask session signing key. Required when `RENDER=true` or `FLASK_ENV=production` (startup fails loudly if unset); local default is `campusloop-demo-secret`.
- `DATABASE_PATH` — SQLite file path; defaults to `data/campusloop.db`.
- `UPLOAD_FOLDER` — folder for optional listing photos; defaults to `data/uploads` (gitignored). Photos must be JPG, PNG, GIF or WebP and at most 2 MB (`MAX_PHOTO_BYTES`), validated by file signature and stored under random names.
- `SESSION_COOKIE_SECURE` — `true`/`1`/`yes`/`on` requires HTTPS cookies; defaults to `true` in production and `false` locally. `SESSION_COOKIE_HTTPONLY=True` and `SESSION_COOKIE_SAMESITE=Lax` are always set.

## Deploy on Render

`render.yaml` defines a Python web service using `gunicorn app:app`, a generated `SECRET_KEY`, `SESSION_COOKIE_SECURE=true`, `/health` as the health check, and a 1 GB persistent disk mounted at `/data` with `DATABASE_PATH=/data/campusloop.db` and `UPLOAD_FOLDER=/data/uploads` (so both the database and uploaded photos survive redeploys). Connect the repository as a Blueprint; Render sets `RENDER=true`, so startup fails loudly if `SECRET_KEY` is missing. After the first deploy, run `python -m app.seed.run_seed` in the Render shell to create the demo colleges, users and listings. Local databases created before the `message` or `photo_filename` columns were added need one `python -m app.seed.run_seed` reset because `create_tables()` never alters existing tables.

## Behavior

- Sign-in uses Werkzeug-hashed passwords stored in `users.password_hash`; `/signup` creates an account for the demo college and signs the user in.
- Logout sends a CSRF-protected POST to `/logout`, clears the session, and updates the header to the signed-out state.
- Discover shows available listings from the signed-in student's college.
- Owners can sell for a fixed price or rent at an hourly rate; rent is charged for each started hour.
- Expressions of interest, handover, and confirmation are recorded with guarded, atomic database updates.
- Every state-changing POST requires a CSRF token.

## Check

Run `python -m tests.check_flow` to test the app, `python tests/_doc_check.py` to confirm these notes still match the code, and `python tests/_phase_check.py 7` to confirm the cleanup checks. This reseeds the demo database and exercises sign-in, search, interest, handover, confirmation, and validation cases.

`.github/workflows/checks.yml` runs those three commands on every push and pull request using Python 3.12 and `requirements.txt`.
