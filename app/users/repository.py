# app/users/repository.py
# Runs the SQL that reads rows in the users table.
# Called by: app/auth/service.py, app/transactions/service.py

from app.db import get_connection


def get_all_users_for_college(college_id):
    connection = get_connection()
    try:
        rows = connection.execute(
            'SELECT * FROM users WHERE college_id = ? ORDER BY name',
            (college_id,),
        ).fetchall()
        return rows
    finally:
        connection.close()


def get_user_by_id(user_id):
    connection = get_connection()
    try:
        row = connection.execute(
            'SELECT * FROM users WHERE id = ?',
            (user_id,),
        ).fetchone()
        return row
    finally:
        connection.close()
