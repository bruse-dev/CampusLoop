# app/listings/routes.py
# Listing routes (discover and related listing pages).
# Called by: app/__init__.py register_routes

from html import escape

from flask import flash
from flask import redirect
from flask import request

from app.auth.service import get_current_user
from app.auth.service import get_login_url
from app.listings.cards import build_category_options
from app.listings.cards import build_condition_options
from app.listings.cards import build_listing_cards
from app.listings.cards import build_mode_text
from app.listings.cards import build_negotiable_badge
from app.listings.cards import build_price_text
from app.listings.cards import build_type_options
from app.listings.cards import format_datetime
from app.listings.cards import get_icon_for_category
from app.listings.service import check_listing_form
from app.listings.service import create_listing
from app.listings.service import get_discover_listings
from app.listings.service import get_listing
from app.listings.service import get_my_listings
from app.web.render import render


def build_interest_section(listing, user):
    if listing["status"] != "available":
        return '<p class="empty-message">This item is not available right now.</p>'
    if listing["owner_id"] == user["id"]:
        return '<p class="empty-message">This is your own listing.</p>'
    return render("interest_form", listing_id=listing["id"], type_options=build_type_options(listing))


def register_routes(app):
    @app.get("/discover")
    def discover():
        user = get_current_user()
        if user is None:
            return redirect(get_login_url())
        search_text = request.args.get("search", "").strip()
        listings = get_discover_listings(user["college_id"], search_text)
        cards = build_listing_cards(listings)
        if cards == "":
            if search_text != "":
                cards = '<p class="empty-message">No listings match your search.</p>'
            else:
                cards = '<p class="empty-message">No listings yet.</p>'
        return render("discover", search_text=escape(search_text), listing_cards=cards)

    @app.get("/listings/<int:listing_id>")
    def listing_detail(listing_id):
        user = get_current_user()
        if user is None:
            return redirect("/profiles")
        listing = get_listing(listing_id)
        if listing is None:
            flash("Listing not found.")
            return redirect("/discover")
        return render(
            "listing_detail",
            listing_icon=get_icon_for_category(listing["category"]),
            listing_title=escape(listing["title"]),
            listing_negotiable_badge=build_negotiable_badge(listing),
            listing_status=listing["status"],
            listing_description=escape(listing["description"]),
            listing_category=escape(listing["category"]),
            listing_mode_text=build_mode_text(listing),
            listing_price_text=build_price_text(listing),
            listing_deposit=str(listing["deposit_amount_recorded"]),
            listing_condition=escape(listing["condition"]),
            listing_pickup_area=escape(listing["pickup_area"]),
            owner_name=escape(listing["owner_name"]),
            available_from=format_datetime(listing["available_from"]),
            available_to=format_datetime(listing["available_to"]),
            interest_section=build_interest_section(listing, user),
        )

    @app.get("/listings/new")
    def new_listing():
        user = get_current_user()
        if user is None:
            return redirect("/profiles")
        return render(
            "listing_form",
            category_options=build_category_options(),
            condition_options=build_condition_options(),
        )

    @app.post("/listings/create")
    def create_listing_page():
        user = get_current_user()
        if user is None:
            return redirect("/profiles")
        error = check_listing_form(request.form)
        if error != "":
            flash(error)
            return redirect("/listings/new")
        create_listing(request.form, user)
        return redirect("/my-listings")

    @app.get("/my-listings")
    def my_listings():
        user = get_current_user()
        if user is None:
            return redirect("/profiles")
        active = []
        reserved = []
        completed = []
        for listing in get_my_listings(user["id"]):
            if listing["status"] == "available":
                active.append(listing)
            if listing["status"] == "reserved":
                reserved.append(listing)
            if listing["status"] == "completed":
                completed.append(listing)
        active_cards = build_listing_cards(active)
        reserved_cards = build_listing_cards(reserved)
        completed_cards = build_listing_cards(completed)
        if active_cards == "":
            active_cards = '<p class="empty-message">Nothing here yet.</p>'
        if reserved_cards == "":
            reserved_cards = '<p class="empty-message">Nothing here yet.</p>'
        if completed_cards == "":
            completed_cards = '<p class="empty-message">Nothing here yet.</p>'
        return render(
            "my_listings",
            active_listings=active_cards,
            reserved_listings=reserved_cards,
            completed_listings=completed_cards,
        )
