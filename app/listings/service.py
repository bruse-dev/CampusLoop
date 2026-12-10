# app/listings/service.py
# Business logic for listing reads, creation and status changes.
# Called by: app/listings/routes.py

from datetime import datetime

from app.listings.repository import get_listing_by_id
from app.listings.repository import get_listings_by_owner
from app.listings.repository import get_listings_for_college
from app.listings.repository import insert_listing
from app.listings.repository import update_listing_status

CATEGORY_NAMES = ['Electronics', 'Lab', 'Drawing', 'Clothing', 'Room', 'Events', 'Other']
CONDITION_NAMES = ['New', 'Like new', 'Good', 'Fair']


def get_discover_listings(college_id, search_text):
    return get_listings_for_college(college_id, search_text)


def get_listing(listing_id):
    return get_listing_by_id(listing_id)


def get_my_listings(owner_id):
    return get_listings_by_owner(owner_id)


def change_listing_status(listing_id, new_status):
    update_listing_status(listing_id, new_status)


def check_listing_form(form):
    title = form.get('title', '').strip()
    description = form.get('description', '').strip()
    pickup_area = form.get('pickup_area', '').strip()
    if title == '' or description == '' or pickup_area == '':
        return 'Title, description and pickup area are required.'
    if form.get('category', '') not in CATEGORY_NAMES:
        return 'Choose a category.'
    if form.get('condition', '') not in CONDITION_NAMES:
        return 'Choose a condition.'
    mode = form.get('mode', '')
    if mode not in ['sell', 'rent', 'both']:
        return 'Choose sell, rent or both.'
    # A selling listing must carry a price, written as digits only.
    if mode in ['sell', 'both'] and not form.get('price', '').isdigit():
        return 'Enter a price for selling.'
    if mode in ['rent', 'both'] and not form.get('rent_per_day', '').isdigit():
        return 'Enter a rent per day.'
    available_from = form.get('available_from', '')
    available_to = form.get('available_to', '')
    if mode in ['rent', 'both'] and (available_from == '' or available_to == ''):
        return 'Rent start and end date and time are required.'
    if mode in ['rent', 'both'] and available_to <= available_from:
        return 'Available to must be after available from.'
    deposit_amount = form.get('deposit_amount', '')
    if deposit_amount != '' and not deposit_amount.isdigit():
        return 'Deposit must be a number.'
    return ''


def create_listing(form, owner):
    price = 0
    if form.get('price', '') != '':
        price = int(form.get('price', ''))
    rent_per_day = 0
    if form.get('rent_per_day', '') != '':
        rent_per_day = int(form.get('rent_per_day', ''))
    deposit = 0
    if form.get('deposit_amount', '') != '':
        deposit = int(form.get('deposit_amount', ''))
    negotiable = 0
    if form.get('negotiable', '') == 'yes':
        negotiable = 1
    available_from = form.get('available_from', '')
    available_to = form.get('available_to', '')
    # Only a renting listing has availability dates.
    if form.get('mode', '') == 'sell':
        available_from = ''
        available_to = ''
    created_at = datetime.now().strftime('%Y-%m-%dT%H:%M:%S')
    return insert_listing(owner['id'], form.get('title', ''), form.get('description', ''), form.get('category', ''), form.get('mode', ''), price, rent_per_day, deposit, form.get('condition', ''), form.get('pickup_area', ''), negotiable, available_from, available_to, created_at)
