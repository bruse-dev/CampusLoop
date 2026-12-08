# app/db.py
# Opens the SQLite database and creates the four tables.
# Called by: every repository.py and app/seed/run_seed.py

import sqlite3

from app.config import DATABASE_PATH

SCHEMA = '''
CREATE TABLE IF NOT EXISTS colleges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    area TEXT NOT NULL,
    city TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL DEFAULT '',
    college_id INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (college_id) REFERENCES colleges (id)
);

CREATE TABLE IF NOT EXISTS listings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT NOT NULL,
    mode TEXT NOT NULL,
    price INTEGER NOT NULL DEFAULT 0,
    rent_per_day INTEGER NOT NULL DEFAULT 0,
    deposit_amount_recorded INTEGER NOT NULL DEFAULT 0,
    condition TEXT NOT NULL,
    image_url TEXT NOT NULL DEFAULT '',
    pickup_area TEXT NOT NULL,
    negotiable INTEGER NOT NULL DEFAULT 0,
    available_from TEXT NOT NULL DEFAULT '',
    available_to TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'available',
    created_at TEXT NOT NULL,
    FOREIGN KEY (owner_id) REFERENCES users (id)
);

CREATE TABLE IF NOT EXISTS transaction_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    listing_id INTEGER NOT NULL,
    owner_id INTEGER NOT NULL,
    recipient_id INTEGER NOT NULL,
    type TEXT NOT NULL,
    agreed_price INTEGER NOT NULL DEFAULT 0,
    rent_start TEXT NOT NULL DEFAULT '',
    rent_end TEXT NOT NULL DEFAULT '',
    deposit_amount_recorded INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'interested',
    owner_confirmed_at TEXT NOT NULL DEFAULT '',
    recipient_confirmed_at TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    FOREIGN KEY (listing_id) REFERENCES listings (id),
    FOREIGN KEY (owner_id) REFERENCES users (id),
    FOREIGN KEY (recipient_id) REFERENCES users (id)
);
'''


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables():
    connection = get_connection()
    connection.executescript(SCHEMA)
    connection.commit()
    connection.close()
