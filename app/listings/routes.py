# app/listings/routes.py
# Listing routes (discover and related listing pages).
# Called by: app/__init__.py register_routes

from flask import flash
from flask import redirect

from app.auth.service import get_current_user
from app.auth.service import get_login_url
from app.listings.cards import build_listing_cards
from app.listings.service import get_discover_listings
from app.web.render import render


def register_routes(app):
    @app.get("/discover")
    def discover():
        user = get_current_user()
        if user is None:
            return redirect(get_login_url())
        search_text = ""
        listings = get_discover_listings(user["college_id"], search_text)
        cards = build_listing_cards(listings)
        if cards == "":
            cards = '<p class="empty-message">No listings yet.</p>'
        return render("discover", search_text="", listing_cards=cards)
