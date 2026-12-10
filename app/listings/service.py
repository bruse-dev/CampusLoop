# app/listings/service.py
# Business logic for listing reads and status changes.
# Called by: app/listings/routes.py

from app.listings.repository import get_listing_by_id
from app.listings.repository import get_listings_for_college
from app.listings.repository import update_listing_status


def get_discover_listings(college_id, search_text):
    return get_listings_for_college(college_id, search_text)


def get_listing(listing_id):
    return get_listing_by_id(listing_id)


def change_listing_status(listing_id, new_status):
    update_listing_status(listing_id, new_status)
