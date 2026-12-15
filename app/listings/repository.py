# app/listings/repository.py
# Database access for listings (queries and status updates).
# Called by: app/listings/service.py

from app.db import get_connection


def get_listings_for_college(college_id, search_text):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT listings.*, users.name AS owner_name FROM listings JOIN users ON users.id = listings.owner_id WHERE users.college_id = ? AND listings.status = 'available' AND listings.title LIKE ? ORDER BY listings.created_at DESC",
            (college_id, "%" + search_text + "%"),
        )
        rows = cursor.fetchall()
        return rows
    finally:
        connection.close()


def get_listings_from_other_colleges(college_id, search_text):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT listings.*, users.name AS owner_name FROM listings JOIN users ON users.id = listings.owner_id WHERE users.college_id != ? AND listings.status = 'available' AND listings.title LIKE ? ORDER BY listings.created_at DESC",
            (college_id, "%" + search_text + "%"),
        )
        rows = cursor.fetchall()
        return rows
    finally:
        connection.close()


def get_listing_by_id(listing_id):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT listings.*, users.name AS owner_name FROM listings JOIN users ON users.id = listings.owner_id WHERE listings.id = ?",
            (listing_id,),
        )
        row = cursor.fetchone()
        return row
    finally:
        connection.close()


def insert_listing(owner_id, title, description, category, mode, price, rent_per_hour, deposit, condition, pickup_area, negotiable, available_from, available_to, created_at):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        # A new listing always starts as available.
        cursor.execute(
            "INSERT INTO listings (owner_id, title, description, category, mode, price, rent_per_hour, deposit_amount_recorded, condition, pickup_area, negotiable, available_from, available_to, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'available', ?)",
            (owner_id, title, description, category, mode, price, rent_per_hour, deposit, condition, pickup_area, negotiable, available_from, available_to, created_at),
        )
        connection.commit()
        new_id = cursor.lastrowid
        return new_id
    finally:
        connection.close()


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


def update_listing_status(listing_id, new_status):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "UPDATE listings SET status = ? WHERE id = ?",
            (new_status, listing_id),
        )
        connection.commit()
    finally:
        connection.close()


def get_listings_by_owner(owner_id):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT listings.*, users.name AS owner_name FROM listings JOIN users ON users.id = listings.owner_id WHERE listings.owner_id = ? ORDER BY listings.created_at DESC",
            (owner_id,),
        )
        rows = cursor.fetchall()
        return rows
    finally:
        connection.close()
