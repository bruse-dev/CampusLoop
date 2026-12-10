# app/transactions/service.py
# Business logic for creating and updating transaction records.
# Called by: app/transactions/routes.py

from datetime import datetime

from app.listings.service import change_listing_status, get_listing
from app.transactions.repository import (get_records_for_owner,
                                         get_records_for_recipient,
                                         insert_record)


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
