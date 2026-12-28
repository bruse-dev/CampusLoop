# app/listings/repository.py
# Database access for listings (queries and status updates).
# Called by: app/listings/routes.py, app/listings/service.py

from contextlib import closing

from app.db import get_connection


def get_listings_for_college(college_id, search_text, category='', mode=''):
    with closing(get_connection()) as connection:
        cursor = connection.cursor()
        if category == '' and mode == '':
            cursor.execute(
                "SELECT listings.*, users.name AS owner_name FROM listings JOIN users ON users.id = listings.owner_id WHERE users.college_id = ? AND listings.status = 'available' AND listings.title LIKE ? ORDER BY listings.created_at DESC",
                (college_id, "%" + search_text + "%"),
            )
        elif category != '' and mode == '':
            cursor.execute(
                "SELECT listings.*, users.name AS owner_name FROM listings JOIN users ON users.id = listings.owner_id WHERE users.college_id = ? AND listings.status = 'available' AND listings.category = ? AND listings.title LIKE ? ORDER BY listings.created_at DESC",
                (college_id, category, "%" + search_text + "%"),
            )
        elif category == '' and mode != '':
            cursor.execute(
                "SELECT listings.*, users.name AS owner_name FROM listings JOIN users ON users.id = listings.owner_id WHERE users.college_id = ? AND listings.status = 'available' AND listings.mode = ? AND listings.title LIKE ? ORDER BY listings.created_at DESC",
                (college_id, mode, "%" + search_text + "%"),
            )
        else:
            cursor.execute(
                "SELECT listings.*, users.name AS owner_name FROM listings JOIN users ON users.id = listings.owner_id WHERE users.college_id = ? AND listings.status = 'available' AND listings.category = ? AND listings.mode = ? AND listings.title LIKE ? ORDER BY listings.created_at DESC",
                (college_id, category, mode, "%" + search_text + "%"),
            )
        rows = cursor.fetchall()
        return rows


def get_listing_by_id(listing_id):
    with closing(get_connection()) as connection:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT listings.*, users.name AS owner_name FROM listings JOIN users ON users.id = listings.owner_id WHERE listings.id = ?",
            (listing_id,),
        )
        row = cursor.fetchone()
        return row


def insert_listing(owner_id, title, description, category, mode, price, rent_per_hour, deposit, condition, pickup_area, negotiable, available_from, available_to, created_at, photo_filename=''):
    with closing(get_connection()) as connection:
        cursor = connection.cursor()
        # A new listing always starts as available.
        cursor.execute(
            "INSERT INTO listings (owner_id, title, description, category, mode, price, rent_per_hour, deposit_amount_recorded, condition, pickup_area, negotiable, available_from, available_to, status, created_at, photo_filename) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'available', ?, ?)",
            (owner_id, title, description, category, mode, price, rent_per_hour, deposit, condition, pickup_area, negotiable, available_from, available_to, created_at, photo_filename),
        )
        connection.commit()
        new_id = cursor.lastrowid
        return new_id


def reserve_listing_if_available(connection, listing_id):
    cursor = connection.execute(
        "UPDATE listings SET status = 'reserved' WHERE id = ? AND status = 'available'",
        (listing_id,),
    )
    return cursor.rowcount


def complete_listing(connection, listing_id):
    connection.execute(
        "UPDATE listings SET status = 'completed' WHERE id = ?",
        (listing_id,),
    )

def get_listings_by_owner(owner_id):
    with closing(get_connection()) as connection:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT listings.*, users.name AS owner_name FROM listings JOIN users ON users.id = listings.owner_id WHERE listings.owner_id = ? ORDER BY listings.created_at DESC",
            (owner_id,),
        )
        rows = cursor.fetchall()
        return rows
