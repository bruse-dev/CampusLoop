# app/db.py
# Opens the SQLite database and creates the four tables.
# Called by: every repository.py and app/seed/run_seed.py

import os
import sqlite3
from contextlib import closing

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
    college_id INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    password_hash TEXT NOT NULL DEFAULT '',
    FOREIGN KEY (college_id) REFERENCES colleges (id)
);

CREATE TABLE IF NOT EXISTS listings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT NOT NULL,
    mode TEXT NOT NULL CHECK (mode IN ('sell', 'rent')),
    price INTEGER NOT NULL DEFAULT 0,
    rent_per_hour INTEGER NOT NULL DEFAULT 0,
    deposit_amount_recorded INTEGER NOT NULL DEFAULT 0,
    condition TEXT NOT NULL,
    pickup_area TEXT NOT NULL,
    negotiable INTEGER NOT NULL DEFAULT 0,
    available_from TEXT NOT NULL DEFAULT '',
    available_to TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'available',
    photo_filename TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    FOREIGN KEY (owner_id) REFERENCES users (id)
);

CREATE TABLE IF NOT EXISTS transaction_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    listing_id INTEGER NOT NULL,
    owner_id INTEGER NOT NULL,
    recipient_id INTEGER NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('buy', 'rent')),
    agreed_price INTEGER NOT NULL DEFAULT 0,
    rent_start TEXT NOT NULL DEFAULT '',
    rent_end TEXT NOT NULL DEFAULT '',
    deposit_amount_recorded INTEGER NOT NULL DEFAULT 0,
    quantity INTEGER NOT NULL DEFAULT 1,
    message TEXT NOT NULL DEFAULT '',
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
    # timeout=5.0 makes SQLite wait up to 5 seconds for a locked database.
    connection = sqlite3.connect(DATABASE_PATH, timeout=5.0)
    connection.execute('PRAGMA foreign_keys = ON')
    connection.row_factory = sqlite3.Row
    return connection


def get_write_connection():
    connection = get_connection()
    connection.execute('BEGIN IMMEDIATE')
    return connection


def create_tables():
    # Called at app startup; CREATE TABLE IF NOT EXISTS never deletes stored rows.
    folder = os.path.dirname(DATABASE_PATH)
    if folder != '':
        os.makedirs(folder, exist_ok=True)
    with closing(get_connection()) as connection:
        connection.executescript(SCHEMA)
        connection.commit()
