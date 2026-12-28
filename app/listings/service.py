# app/listings/service.py
# Business logic for listing reads, creation and status changes.
# Called by: app/listings/routes.py, app/transactions/service.py, app/transactions/repository.py

from datetime import datetime
import os
import secrets

from app.config import MAX_PHOTO_BYTES, UPLOAD_FOLDER
from app.listings.repository import get_listing_by_id
from app.listings.repository import complete_listing
from app.listings.repository import insert_listing
from app.listings.repository import reserve_listing_if_available
from app.web.render import is_valid_amount

CATEGORY_NAMES = ['Electronics', 'Lab', 'Drawing', 'Clothing', 'Room', 'Events', 'Other']
CONDITION_NAMES = ['New', 'Like new', 'Good', 'Fair']


def get_listing(listing_id):
    return get_listing_by_id(listing_id)


def reserve_listing_in_write(connection, listing_id):
    return reserve_listing_if_available(connection, listing_id)


def complete_listing_in_write(connection, listing_id):
    complete_listing(connection, listing_id)


def is_leap_year(year):
    if year % 4 != 0:
        return False
    if year % 100 != 0:
        return True
    return year % 400 == 0


def days_in_month(year, month):
    if month == 2:
        if is_leap_year(year):
            return 29
        return 28
    if month == 4 or month == 6 or month == 9 or month == 11:
        return 30
    return 31


def is_valid_datetime_text(text):
    # Datetime must match YYYY-MM-DDTHH:MM and hold real date parts.
    if len(text) != 16:
        return False
    for index in [0, 1, 2, 3, 5, 6, 8, 9, 11, 12, 14, 15]:
        if text[index] < '0' or text[index] > '9':
            return False
    if text[4] != '-' or text[7] != '-' or text[10] != 'T' or text[13] != ':':
        return False
    year = int(text[0:4])
    month = int(text[5:7])
    day = int(text[8:10])
    hour = int(text[11:13])
    minute = int(text[14:16])
    if year < 1900 or year > 9999 or month < 1 or month > 12:
        return False
    if day < 1 or day > days_in_month(year, month):
        return False
    if hour > 23 or minute > 59:
        return False
    return True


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
    if mode not in ['sell', 'rent']:
        return 'Choose sell or rent.'
    # A selling listing must carry a price, written as ASCII digits only.
    if mode == 'sell' and not is_valid_amount(form.get('price', '')):
        return 'Enter a price for selling.'
    if mode == 'rent' and not is_valid_amount(form.get('rent_per_hour', '')):
        return 'Enter a rent per hour.'
    if mode == 'rent' and form.get('price', '') != '' and not is_valid_amount(form.get('price', '')):
        return 'Enter a valid price.'
    if mode == 'sell' and form.get('rent_per_hour', '') != '' and not is_valid_amount(form.get('rent_per_hour', '')):
        return 'Enter a valid rent per hour.'
    available_from = form.get('available_from', '')
    available_to = form.get('available_to', '')
    if mode == 'rent':
        if not is_valid_datetime_text(available_from) or not is_valid_datetime_text(available_to):
            return 'Enter valid rent start and end date and time.'
        if available_to <= available_from:
            return 'Available to must be after available from.'
    deposit_amount = form.get('deposit_amount', '')
    if mode == 'rent' and not is_valid_amount(deposit_amount):
        return 'Enter a deposit for renting.'
    if deposit_amount != '' and not is_valid_amount(deposit_amount):
        return 'Deposit must be a number.'
    return ''


def detect_photo_extension(header):
    if header.startswith(b'\xff\xd8\xff'):
        return '.jpg'
    if header.startswith(b'\x89PNG\r\n\x1a\n'):
        return '.png'
    if header.startswith(b'GIF87a') or header.startswith(b'GIF89a'):
        return '.gif'
    if header.startswith(b'RIFF') and header[8:12] == b'WEBP':
        return '.webp'
    return ''


def photo_has_file(photo):
    if photo is None:
        return False
    return photo.filename != ''


def check_listing_photo(photo):
    # Validate uploaded size and real image signature, never the client filename alone.
    if not photo_has_file(photo):
        return ''
    photo.stream.seek(0, 2)
    size = photo.stream.tell()
    photo.stream.seek(0)
    header = photo.stream.read(12)
    photo.stream.seek(0)
    if size <= 0 or size > MAX_PHOTO_BYTES:
        return 'Photo must be 2 MB or smaller.'
    if detect_photo_extension(header) == '':
        return 'Photo must be a JPG, PNG, GIF or WebP image.'
    return ''


def save_listing_photo(photo):
    if not photo_has_file(photo):
        return ''
    header = photo.stream.read(12)
    photo.stream.seek(0)
    extension = detect_photo_extension(header)
    filename = secrets.token_hex(16) + extension
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    photo.save(os.path.join(UPLOAD_FOLDER, filename))
    return filename


def create_listing(form, owner, photo_filename=''):
    mode = form.get('mode', '')
    price = 0
    if mode == 'sell' and is_valid_amount(form.get('price', '')):
        price = int(form.get('price', ''))
    rent_per_hour = 0
    if mode == 'rent' and is_valid_amount(form.get('rent_per_hour', '')):
        rent_per_hour = int(form.get('rent_per_hour', ''))
    deposit = 0
    if mode == 'rent' and is_valid_amount(form.get('deposit_amount', '')):
        deposit = int(form.get('deposit_amount', ''))
    negotiable = 0
    if form.get('negotiable', '') == 'yes':
        negotiable = 1
    available_from = form.get('available_from', '')
    available_to = form.get('available_to', '')
    # Only a renting listing has availability dates.
    if mode == 'sell':
        available_from = ''
        available_to = ''
    created_at = datetime.now().strftime('%Y-%m-%dT%H:%M:%S')
    return insert_listing(owner['id'], form.get('title', ''), form.get('description', ''), form.get('category', ''), mode, price, rent_per_hour, deposit, form.get('condition', ''), form.get('pickup_area', ''), negotiable, available_from, available_to, created_at, photo_filename)
