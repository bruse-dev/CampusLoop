# app/users/repository.py
# Runs the SQL that reads and inserts rows in the users table.
# Called by: app/auth/service.py, app/transactions/service.py

from contextlib import closing
from datetime import datetime

from app.db import get_connection


def get_all_users_for_college(college_id):
    with closing(get_connection()) as connection:
        rows = connection.execute(
            'SELECT * FROM users WHERE college_id = ? ORDER BY name',
            (college_id,),
        ).fetchall()
        return rows


def get_user_by_id(user_id):
    with closing(get_connection()) as connection:
        row = connection.execute(
            'SELECT * FROM users WHERE id = ?',
            (user_id,),
        ).fetchone()
        return row


def get_user_by_email(email):
    with closing(get_connection()) as connection:
        row = connection.execute(
            'SELECT * FROM users WHERE email = ?',
            (email,),
        ).fetchone()
        return row


def insert_user(name, email, college_id, password_hash):
    created_at = datetime.now().strftime('%Y-%m-%dT%H:%M:%S')
    with closing(get_connection()) as connection:
        cursor = connection.execute(
            'INSERT INTO users (name, email, college_id, created_at, password_hash) '
            'VALUES (?, ?, ?, ?, ?)',
            (name, email, college_id, created_at, password_hash),
        )
        connection.commit()
        return cursor.lastrowid
