# app/transactions/service.py
# Business logic for creating and updating transaction records.
# Called by: app/transactions/routes.py

from datetime import datetime

from app.listings.service import get_listing, is_valid_datetime_text
from app.transactions.repository import (cancel_record_if_interested,
                                          confirm_participant, get_record_by_id,
                                          get_records_for_owner,
                                          get_records_for_recipient,
                                          insert_record_and_reserve_listing,
                                          mark_handed_over_if_owner)
from app.users.repository import get_user_by_id
from app.web.render import is_valid_amount


def calculate_rent_price(rent_per_hour, start_text, end_text):
    # Rent is charged for each started hour at the listed hourly rate.
    start_time = datetime.strptime(start_text, '%Y-%m-%dT%H:%M')
    end_time = datetime.strptime(end_text, '%Y-%m-%dT%H:%M')
    total_minutes = int((end_time - start_time).total_seconds() // 60)
    hours = (total_minutes + 59) // 60
    return rent_per_hour * hours


def read_interest_form(form):
    values = {}
    values['quantity'] = form.get('quantity', '1')
    if values['quantity'] == '':
        values['quantity'] = '1'
    values['rent_start'] = form.get('rent_start', '')
    values['rent_end'] = form.get('rent_end', '')
    values['message'] = form.get('message', '').strip()
    return values


def check_interest_request(listing, values):
    quantity_text = values['quantity']
    if not is_valid_amount(quantity_text) or int(quantity_text) < 1:
        return 'Quantity must be a whole number of at least 1.'
    if len(values['message']) > 300:
        return 'Message must be 300 characters or fewer.'
    if listing['mode'] != 'rent':
        return ''
    rent_start = values['rent_start']
    rent_end = values['rent_end']
    if not is_valid_datetime_text(rent_start) or not is_valid_datetime_text(rent_end):
        return 'Enter valid rent start and end date and time.'
    if rent_end <= rent_start:
        return 'Rent end must be after rent start.'
    if rent_start < listing['available_from'] or rent_end > listing['available_to']:
        return 'Rent dates must be inside the available window.'
    return ''


def express_interest(listing_id, recipient, form):
    listing = get_listing(listing_id)
    if listing is None:
        return 'Listing not found.'
    if listing['status'] != 'available':
        return 'This item is not available.'
    if listing['owner_id'] == recipient['id']:
        return 'You cannot request your own listing.'
    values = read_interest_form(form)
    record_type = 'buy'
    if listing['mode'] == 'rent':
        record_type = 'rent'
    error = check_interest_request(listing, values)
    if error != '':
        return error
    if record_type == 'buy':
        agreed_price = listing['price'] * int(values['quantity'])
        rent_start = ''
        rent_end = ''
        deposit = 0
    else:
        agreed_price = calculate_rent_price(listing['rent_per_hour'], values['rent_start'], values['rent_end']) * int(values['quantity'])
        rent_start = values['rent_start']
        rent_end = values['rent_end']
        deposit = listing['deposit_amount_recorded']
    created_at = datetime.now().strftime('%Y-%m-%dT%H:%M:%S')
    new_id = insert_record_and_reserve_listing(listing_id, listing['owner_id'], recipient['id'], record_type, int(values['quantity']), agreed_price, rent_start, rent_end, deposit, created_at, values['message'])
    if new_id == 0:
        return 'This item is not available.'
    return ''


def add_record_details(record):
    view = dict(record)
    listing = get_listing(view['listing_id'])
    owner = get_user_by_id(view['owner_id'])
    recipient = get_user_by_id(view['recipient_id'])
    if listing is None:
        view['listing_title'] = ''
    else:
        view['listing_title'] = listing['title']
    if owner is None:
        view['owner_name'] = ''
        view['owner_email'] = ''
    else:
        view['owner_name'] = owner['name']
        view['owner_email'] = owner['email']
    if recipient is None:
        view['recipient_name'] = ''
        view['recipient_email'] = ''
    else:
        view['recipient_name'] = recipient['name']
        view['recipient_email'] = recipient['email']
    return view


def build_record_views(records):
    views = []
    for record in records:
        views.append(add_record_details(record))
    return views


def get_my_records(user_id):
    owner_records = build_record_views(get_records_for_owner(user_id))
    recipient_records = build_record_views(get_records_for_recipient(user_id))
    return {'owner_records': owner_records, 'recipient_records': recipient_records}


def mark_handed_over(record_id, user):
    record = get_record_by_id(record_id)
    if record is None:
        return 'Record not found.'
    if record['owner_id'] != user['id']:
        return 'Only the owner can mark an item as handed over.'
    if record['status'] != 'interested':
        return 'This record is not waiting for handover.'
    if mark_handed_over_if_owner(record_id, user['id']) == 0:
        return 'This record is not waiting for handover.'
    return ''


def confirm_completion(record_id, user):
    record = get_record_by_id(record_id)
    if record is None:
        return 'Record not found.'
    if record['status'] != 'handed_over':
        return 'Handover must happen before confirming.'
    now = datetime.now().strftime('%Y-%m-%dT%H:%M:%S')
    result = confirm_participant(record_id, user['id'], now)
    if result == 'already':
        return 'You already confirmed.'
    if result == 'forbidden':
        return 'You are not part of this record.'
    if result == 'not_ready':
        return 'Handover must happen before confirming.'
    return ''


def cancel_interest(record_id, user):
    record = get_record_by_id(record_id)
    if record is None:
        return 'Record not found.'
    if record['status'] != 'interested':
        return 'Only an interested record can be cancelled.'
    result = cancel_record_if_interested(record_id, user['id'])
    if result == 'forbidden':
        return 'You are not part of this record.'
    if result == 'not_ready':
        return 'Only an interested record can be cancelled.'
    return ''
