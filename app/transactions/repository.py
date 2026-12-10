# app/transactions/repository.py
# Runs the SQL that reads and adds rows in the transaction_records table.
# Called by: app/transactions/service.py

from app.db import get_connection


def insert_record(listing_id, owner_id, recipient_id, record_type, agreed_price, rent_start, rent_end, deposit, created_at):
    connection = get_connection()
    cursor = connection.execute(
        'INSERT INTO transaction_records '
        '(listing_id, owner_id, recipient_id, type, agreed_price, rent_start, rent_end, deposit_amount_recorded, status, created_at) '
        'VALUES (?, ?, ?, ?, ?, ?, ?, ?, \'interested\', ?)',
        (listing_id, owner_id, recipient_id, record_type, agreed_price, rent_start, rent_end, deposit, created_at),
    )
    connection.commit()
    new_id = cursor.lastrowid
    connection.close()
    return new_id
