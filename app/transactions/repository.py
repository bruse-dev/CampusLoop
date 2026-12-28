# app/transactions/repository.py
# Runs the SQL that reads and writes rows in the transaction_records table.
# Called by: app/transactions/service.py

from contextlib import closing

from app.db import get_connection
from app.db import get_write_connection
from app.listings.service import complete_listing_in_write
from app.listings.service import reserve_listing_in_write

SELECT_RECORDS = 'SELECT transaction_records.* FROM transaction_records '


def insert_record_and_reserve_listing(listing_id, owner_id, recipient_id, record_type, quantity, agreed_price, rent_start, rent_end, deposit, created_at, message=''):
    with closing(get_write_connection()) as connection:
        reserved = reserve_listing_in_write(connection, listing_id)
        if reserved == 0:
            connection.rollback()
            return 0
        cursor = connection.execute(
            'INSERT INTO transaction_records '
            '(listing_id, owner_id, recipient_id, type, quantity, agreed_price, rent_start, rent_end, deposit_amount_recorded, status, created_at, message) '
            'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, \'interested\', ?, ?)',
            (listing_id, owner_id, recipient_id, record_type, quantity, agreed_price, rent_start, rent_end, deposit, created_at, message),
        )
        connection.commit()
        new_id = cursor.lastrowid
        return new_id


def mark_handed_over_if_owner(record_id, user_id):
    with closing(get_write_connection()) as connection:
        cursor = connection.execute(
            "UPDATE transaction_records SET status = 'handed_over' WHERE id = ? AND owner_id = ? AND status = 'interested'",
            (record_id, user_id),
        )
        changed = cursor.rowcount
        connection.commit()
        return changed


def cancel_record_if_interested(record_id, user_id):
    with closing(get_write_connection()) as connection:
        record = connection.execute(
            'SELECT * FROM transaction_records WHERE id = ?',
            (record_id,),
        ).fetchone()
        if record is None or record['status'] != 'interested':
            connection.rollback()
            return 'not_ready'
        if user_id != record['owner_id'] and user_id != record['recipient_id']:
            connection.rollback()
            return 'forbidden'
        connection.execute(
            "UPDATE transaction_records SET status = 'cancelled' WHERE id = ? AND status = 'interested'",
            (record_id,),
        )
        connection.execute(
            "UPDATE listings SET status = 'available' WHERE id = ? AND status = 'reserved'",
            (record['listing_id'],),
        )
        connection.commit()
        return ''


def confirm_participant(record_id, user_id, now):
    with closing(get_write_connection()) as connection:
        record = connection.execute(
            'SELECT * FROM transaction_records WHERE id = ?',
            (record_id,),
        ).fetchone()
        if record is None or record['status'] != 'handed_over':
            connection.rollback()
            return 'not_ready'
        if user_id == record['owner_id']:
            if record['owner_confirmed_at'] != '':
                connection.rollback()
                return 'already'
            connection.execute(
                'UPDATE transaction_records SET owner_confirmed_at = ? WHERE id = ?',
                (now, record_id),
            )
        elif user_id == record['recipient_id']:
            if record['recipient_confirmed_at'] != '':
                connection.rollback()
                return 'already'
            connection.execute(
                'UPDATE transaction_records SET recipient_confirmed_at = ? WHERE id = ?',
                (now, record_id),
            )
        else:
            connection.rollback()
            return 'forbidden'
        updated = connection.execute(
            'SELECT * FROM transaction_records WHERE id = ?',
            (record_id,),
        ).fetchone()
        if updated['owner_confirmed_at'] != '' and updated['recipient_confirmed_at'] != '':
            connection.execute(
                "UPDATE transaction_records SET status = 'completed' WHERE id = ? AND status = 'handed_over'",
                (record_id,),
            )
            complete_listing_in_write(connection, updated['listing_id'])
        connection.commit()
        return ''


def get_records_for_owner(owner_id):
    with closing(get_connection()) as connection:
        rows = connection.execute(
            SELECT_RECORDS + 'WHERE owner_id = ? ORDER BY created_at DESC',
            (owner_id,),
        ).fetchall()
        return rows


def get_records_for_recipient(recipient_id):
    with closing(get_connection()) as connection:
        rows = connection.execute(
            SELECT_RECORDS + 'WHERE recipient_id = ? ORDER BY created_at DESC',
            (recipient_id,),
        ).fetchall()
        return rows


def get_record_by_id(record_id):
    with closing(get_connection()) as connection:
        row = connection.execute(
            SELECT_RECORDS + 'WHERE id = ?',
            (record_id,),
        ).fetchone()
        return row
