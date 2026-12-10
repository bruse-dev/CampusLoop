# app/colleges/repository.py
# Runs the SQL that reads rows in the colleges table.
# Called by: app/auth/service.py, app/web/routes.py

from app.db import get_connection


def get_college_by_id(college_id):
    connection = get_connection()
    row = connection.execute(
        'SELECT * FROM colleges WHERE id = ?',
        (college_id,),
    ).fetchone()
    connection.close()
    return row
