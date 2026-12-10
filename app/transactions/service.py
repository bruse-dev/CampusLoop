# app/transactions/service.py
# Business logic for creating and updating transaction records.
# Called by: app/transactions/routes.py

from datetime import datetime

from app.listings.service import change_listing_status, get_listing
from app.transactions.repository import (get_record_by_id, get_records_for_owner,
                                         get_records_for_recipient, insert_record,
                                         set_owner_confirmed, set_recipient_confirmed,
                                         update_record_status)


def express_interest(listing_id, recipient, form):
    listing = get_listing(listing_id)
    if listing is None:
        return 'Listing not found.'
    if listing['status'] != 'available':
        return 'This item is not available.'
    if listing['owner_id'] == recipient['id']:
        return 'You cannot request your own listing.'
    request_type = form.get('type', '')
    if request_type != 'buy' and request_type != 'rent':
        return 'Choose Buy or Rent.'
    if request_type == 'buy' and listing['mode'] == 'rent':
        return 'This item is only for rent.'
    if request_type == 'rent' and listing['mode'] == 'sell':
        return 'This item is only for sale.'
    rent_start = form.get('rent_start', '')
    rent_end = form.get('rent_end', '')
    if request_type == 'rent':
        if rent_start == '' or rent_end == '':
            return 'Rent start and end date and time are required.'
        if rent_end <= rent_start:
            return 'Rent end must be after rent start.'
        if rent_start < listing['available_from'] or rent_end > listing['available_to']:
            return 'Rent dates must be inside the available window.'
    if request_type == 'buy':
        agreed_price = listing['price']
        rent_start = ''
        rent_end = ''
        deposit = 0
    else:
        start_time = datetime.strptime(rent_start, '%Y-%m-%dT%H:%M')
        end_time = datetime.strptime(rent_end, '%Y-%m-%dT%H:%M')
        days = (end_time - start_time).days
        if days < 1:
            days = 1
        agreed_price = listing['rent_per_day'] * days
        deposit = listing['deposit_amount_recorded']
    created_at = datetime.now().strftime('%Y-%m-%dT%H:%M:%S')
    insert_record(listing_id, listing['owner_id'], recipient['id'], request_type,
                  agreed_price, rent_start, rent_end, deposit, created_at)
    change_listing_status(listing_id, 'reserved')
    return ''


def get_my_records(user_id):
    return {
        'owner_records': get_records_for_owner(user_id),
        'recipient_records': get_records_for_recipient(user_id),
    }


def mark_handed_over(record_id, user):
    record = get_record_by_id(record_id)
    if record is None:
        return 'Record not found.'
    if record['owner_id'] != user['id']:
        return 'Only the owner can mark an item as handed over.'
    if record['status'] != 'interested':
        return 'This record is not waiting for handover.'
    update_record_status(record_id, 'handed_over')
    return ''


def confirm_completion(record_id, user):
    record = get_record_by_id(record_id)
    if record is None:
        return 'Record not found.'
    if record['status'] != 'handed_over':
        return 'Handover must happen before confirming.'
    now = datetime.now().strftime('%Y-%m-%dT%H:%M:%S')
    if user['id'] == record['owner_id']:
        if record['owner_confirmed_at'] != '':
            return 'You already confirmed.'
        set_owner_confirmed(record_id, now)
    elif user['id'] == record['recipient_id']:
        if record['recipient_confirmed_at'] != '':
            return 'You already confirmed.'
        set_recipient_confirmed(record_id, now)
    else:
        return 'You are not part of this record.'
    record = get_record_by_id(record_id)
    if record['owner_confirmed_at'] != '' and record['recipient_confirmed_at'] != '':
        update_record_status(record_id, 'completed')
        change_listing_status(record['listing_id'], 'completed')
    return ''
