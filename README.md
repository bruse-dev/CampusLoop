# CampusLoop

Campus marketplace for demo college accounts. It records agreements only; no payments happen in the app.

## Run

1. `pip install -r requirements.txt`
2. `python -m app.seed.run_seed`
3. `flask --app app run --debug`

Open http://127.0.0.1:5000 and choose a profile from `/profiles`.

## Behavior

- Sign-in and sign-out use the profile picker; password login and signup are not part of the app.
- Logout sends a CSRF-protected POST to `/profiles/logout`, clears the session profile, and updates the header to the signed-out state.
- Discover shows available listings from the signed-in student's college.
- Owners can sell for a fixed price or rent at an hourly rate; rent is charged for each started hour.
- Expressions of interest, handover, and confirmation are recorded with guarded, atomic database updates.
- Every state-changing POST requires a CSRF token.

## Check

Run `python check_flow.py` to test the app, and `python _doc_check.py` to confirm these notes still match the code. This reseeds the demo database and exercises sign-in, search, interest, handover, confirmation, and validation cases.
