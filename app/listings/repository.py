# app/listings/repository.py
# Database access for listings (queries and status updates).
# Called by: app/listings/service.py

from app.db import get_connection


def get_listings_for_college(college_id, search_text):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "SELECT listings.*, users.name AS owner_name FROM listings JOIN users ON users.id = listings.owner_id WHERE users.college_id = ? AND listings.title LIKE ? ORDER BY CASE WHEN listings.status = 'available' THEN 0 ELSE 1 END, listings.created_at DESC",
        (college_id, "%" + search_text + "%"),
    )
    rows = cursor.fetchall()
    connection.close()
    return rows


def get_listing_by_id(listing_id):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "SELECT listings.*, users.name AS owner_name FROM listings JOIN users ON users.id = listings.owner_id WHERE listings.id = ?",
        (listing_id,),
    )
    row = cursor.fetchone()
    connection.close()
    return row


def update_listing_status(listing_id, new_status):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "UPDATE listings SET status = ? WHERE id = ?",
        (new_status, listing_id),
    )
    connection.commit()
    connection.close()
