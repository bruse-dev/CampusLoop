# app/users/repository.py
# Runs the SQL that reads and adds rows in the users table.
# Called by: app/auth/service.py, app/listings/service.py, app/transactions/service.py

from app.db import get_connection


def get_all_users_for_college(college_id):
    connection = get_connection()
    rows = connection.execute(
        'SELECT * FROM users WHERE college_id = ? ORDER BY name',
        (college_id,),
    ).fetchall()
    connection.close()
    return rows


def get_user_by_id(user_id):
    connection = get_connection()
    row = connection.execute(
        'SELECT * FROM users WHERE id = ?',
        (user_id,),
    ).fetchone()
    connection.close()
    return row


def get_user_by_email(email):
    connection = get_connection()
    row = connection.execute(
        'SELECT * FROM users WHERE email = ?',
        (email,),
    ).fetchone()
    connection.close()
    return row


def insert_user(name, email, password_hash, college_id, created_at):
    connection = get_connection()
    cursor = connection.execute(
        'INSERT INTO users (name, email, password_hash, college_id, created_at) '
        'VALUES (?, ?, ?, ?, ?)',
        (name, email, password_hash, college_id, created_at),
    )
    connection.commit()
    new_id = cursor.lastrowid
    connection.close()
    return new_id
