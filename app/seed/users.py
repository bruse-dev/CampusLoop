# app/seed/users.py
# Inserts the five fixed demo users used by the seed run.
# Called by: app/seed/run_seed.py


def add_users(connection):
    names = ['Aarav', 'Diya', 'Kabir', 'Meera', 'Rohan']
    for name in names:
        email = name.lower() + '@collegea.example'
        connection.execute(
            'INSERT INTO users (name, email, college_id, created_at) VALUES (?, ?, ?, ?)',
            (name, email, 1, '2026-12-01T09:00:00'),
        )
