# app/transactions/repository.py
# Runs the SQL that reads and adds rows in the transaction_records table.
# Called by: app/transactions/service.py

from app.db import get_connection

SELECT_RECORDS = 'SELECT transaction_records.*, listings.title AS listing_title, owner.name AS owner_name, recipient.name AS recipient_name, owner.email AS owner_email, recipient.email AS recipient_email FROM transaction_records JOIN listings ON listings.id = transaction_records.listing_id JOIN users AS owner ON owner.id = transaction_records.owner_id JOIN users AS recipient ON recipient.id = transaction_records.recipient_id '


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

def get_records_for_owner(owner_id):
    connection = get_connection()
    rows = connection.execute(
        SELECT_RECORDS + 'WHERE transaction_records.owner_id = ? ORDER BY transaction_records.created_at DESC',
        (owner_id,),
    ).fetchall()
    connection.close()
    return rows

def get_records_for_recipient(recipient_id):
    connection = get_connection()
    rows = connection.execute(
        SELECT_RECORDS + 'WHERE transaction_records.recipient_id = ? ORDER BY transaction_records.created_at DESC',
        (recipient_id,),
    ).fetchall()
    connection.close()
    return rows

def get_record_by_id(record_id):
    connection = get_connection()
    row = connection.execute(
        SELECT_RECORDS + 'WHERE transaction_records.id = ?',
        (record_id,),
    ).fetchone()
    connection.close()
    return row

def update_record_status(record_id, new_status):
    connection = get_connection()
    connection.execute(
        'UPDATE transaction_records SET status = ? WHERE id = ?',
        (new_status, record_id),
    )
    connection.commit()
    connection.close()

def set_owner_confirmed(record_id, time_text):
    connection = get_connection()
    connection.execute(
        'UPDATE transaction_records SET owner_confirmed_at = ? WHERE id = ?',
        (time_text, record_id),
    )
    connection.commit()
    connection.close()

def set_recipient_confirmed(record_id, time_text):
    connection = get_connection()
    connection.execute(
        'UPDATE transaction_records SET recipient_confirmed_at = ? WHERE id = ?',
        (time_text, record_id),
    )
    connection.commit()
    connection.close()
