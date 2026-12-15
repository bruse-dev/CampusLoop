# app/seed/run_seed.py
# Rebuilds the database and fills it with the demo seed data.
# Called by: the developer with python -m app.seed.run_seed

import os

from app.config import DATABASE_PATH
from app.db import create_tables, get_connection
from app.seed.colleges import add_colleges
from app.seed.users import add_users
from app.seed.listings import add_listings


def run_seed():
    if os.path.exists(DATABASE_PATH):
        os.remove(DATABASE_PATH)
    create_tables()
    connection = get_connection()
    add_colleges(connection)
    add_users(connection)
    add_listings(connection)
    connection.commit()
    connection.close()
    print('Seeded: 3 colleges, 5 users, 6 listings')


if __name__ == '__main__':
    run_seed()
