# app/seed/users.py
# Inserts the five fixed demo users with hashed passwords.
# Called by: app/seed/run_seed.py

from werkzeug.security import generate_password_hash


def add_users(connection):
    names = ['Aarav', 'Diya', 'Kabir', 'Meera', 'Rohan']
    for name in names:
        email = name.lower() + '@collegea.example'
        password_hash = generate_password_hash('campus123')
        connection.execute(
            'INSERT INTO users (name, email, password_hash, college_id, created_at) '
            'VALUES (?, ?, ?, ?, ?)',
            (name, email, password_hash, 1, '2026-12-01T09:00:00'),
        )
