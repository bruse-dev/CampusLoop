# app/listings/routes.py
# Listing routes (discover and related listing pages).
# Called by: app/__init__.py register_routes

from html import escape

from flask import flash, redirect, request, session

from app.auth.service import get_current_user
from app.listings.cards import (build_availability_line, build_category_options,
                                build_condition_options, build_deposit_line,
                                build_listing_cards, build_mode_text,
                                build_negotiable_badge, build_price_text,
                                format_status, get_icon_for_category)
from app.listings.service import (check_listing_form, create_listing,
                                  get_discover_listings, get_listing,
                                  get_my_listings, get_other_college_listings)
from app.web.render import (build_csrf_input, is_valid_csrf, is_valid_id,
                            render)

FORM_SESSION_KEY = 'listing_form_values'


def empty_listing_form():
    values = {}
    values['title'] = ''
    values['description'] = ''
    values['category'] = ''
    values['mode'] = ''
    values['price'] = ''
    values['rent_per_hour'] = ''
    values['deposit_amount'] = ''
    values['condition'] = ''
    values['pickup_area'] = ''
    values['negotiable'] = ''
    values['available_from'] = ''
    values['available_to'] = ''
    return values


def read_listing_form(form):
    values = {}
    values['title'] = form.get('title', '')
    values['description'] = form.get('description', '')
    values['category'] = form.get('category', '')
    values['mode'] = form.get('mode', '')
    values['price'] = form.get('price', '')
    values['rent_per_hour'] = form.get('rent_per_hour', '')
    values['deposit_amount'] = form.get('deposit_amount', '')
    values['condition'] = form.get('condition', '')
    values['pickup_area'] = form.get('pickup_area', '')
    values['available_from'] = form.get('available_from', '')
    values['available_to'] = form.get('available_to', '')
    values['negotiable'] = ''
    if form.get('negotiable', '') == 'yes':
        values['negotiable'] = 'yes'
    return values


def build_mode_choice_section():
    html = '<h2>Choose one</h2>'
    html = html + '<p class="inline-form">'
    html = html + '<a class="button" href="/listings/new?mode=sell">Sell an item</a>'
    html = html + '<a class="button" href="/listings/new?mode=rent">Rent an item</a>'
    return html + '</p>'


def listing_form_redirect(form):
    mode = form.get('mode', '')
    if mode not in ['sell', 'rent']:
        mode = ''
    return redirect('/listings/new?mode=' + mode)


def build_listing_form_section(values):
    mode = values.get('mode', '')
    if mode not in ['sell', 'rent']:
        return build_mode_choice_section()
    html = '<form class="form-box" method="post" action="/listings/create">'
    html = html + build_csrf_input()
    html = html + '<input type="hidden" name="mode" value="' + escape(mode) + '">'
    html = html + '<div class="form-row"><label for="title">Title</label><input type="text" id="title" name="title" value="' + escape(values.get('title', '')) + '" required></div>'
    html = html + '<div class="form-row"><label for="description">Description</label><textarea id="description" name="description" rows="4" required>' + escape(values.get('description', '')) + '</textarea></div>'
    html = html + '<div class="form-row"><label for="category">Category</label><select id="category" name="category" required>' + build_category_options(values.get('category', '')) + '</select></div>'
    checked = ''
    if values.get('negotiable', '') == 'yes':
        checked = ' checked'
    badge = '<span class="badge badge-negotiable">Price Negotiable</span>'
    negotiable_row = '<div class="form-row"><label for="negotiable">' + badge + '</label><input type="checkbox" id="negotiable" name="negotiable" value="yes"' + checked + '></div>'
    if mode == 'sell':
        html = html + '<div class="form-row"><label for="price">Sale price in ₹</label><input type="number" id="price" name="price" min="0" value="' + escape(values.get('price', '')) + '" required></div>'
        html = html + negotiable_row
    else:
        html = html + '<div class="form-row"><label for="rent_per_hour">Rent per hour in ₹</label><input type="number" id="rent_per_hour" name="rent_per_hour" min="0" value="' + escape(values.get('rent_per_hour', '')) + '" required></div>'
        html = html + negotiable_row
        html = html + '<div class="form-row"><label for="deposit_amount">Deposit in ₹ (required for Rent)</label><input type="number" id="deposit_amount" name="deposit_amount" min="0" value="' + escape(values.get('deposit_amount', '')) + '" required></div>'
        html = html + '<div class="form-row"><label for="available_from">Available from</label><input type="datetime-local" id="available_from" name="available_from" value="' + escape(values.get('available_from', '')) + '" required></div>'
        html = html + '<div class="form-row"><label for="available_to">Available to</label><input type="datetime-local" id="available_to" name="available_to" value="' + escape(values.get('available_to', '')) + '" required></div>'
    html = html + '<div class="form-row"><label for="condition">Condition</label><select id="condition" name="condition" required>' + build_condition_options(values.get('condition', '')) + '</select></div>'
    html = html + '<div class="form-row"><label for="pickup_area">Pickup area</label><input type="text" id="pickup_area" name="pickup_area" value="' + escape(values.get('pickup_area', '')) + '" required></div>'
    html = html + '<button class="button" type="submit">Publish listing</button></form>'
    return html


def build_interest_section(listing, user):
    if listing["status"] != "available":
        return '<p class="empty-message">This item is not available right now.</p>'
    if listing["owner_id"] == user["id"]:
        return '<p class="empty-message">This is your own listing.</p>'
    rent_fields = ''
    if listing["mode"] == 'rent':
        rent_fields = '  <p>Rent start and end are needed only if you choose Rent.</p>\n'
        rent_fields = rent_fields + '  <p>Rent costs the listed hourly rate for each started hour.</p>\n'
        rent_fields = rent_fields + '  <div class="form-row"><label for="rent_start">Rent start</label><input type="datetime-local" id="rent_start" name="rent_start"></div>\n'
        rent_fields = rent_fields + '  <div class="form-row"><label for="rent_end">Rent end</label><input type="datetime-local" id="rent_end" name="rent_end"></div>'
    return render(
        "interest_form",
        listing_id=listing["id"],
        rent_fields=rent_fields,
    )


def register_routes(app):
    @app.get("/discover")
    def discover():
        user = get_current_user()
        if user is None:
            return redirect("/profiles")
        search_text = request.args.get("search", "").strip()
        listings = get_discover_listings(user["college_id"], search_text)
        cards = build_listing_cards(listings)
        if cards == "":
            if search_text != "":
                cards = '<p class="empty-message">No listings match your search.</p>'
            else:
                cards = '<p class="empty-message">No listings yet.</p>'
        other_listings = get_other_college_listings(user["college_id"], search_text)
        other_cards = build_listing_cards(other_listings)
        other_college_section = ""
        if other_cards != "":
            other_college_section = '<h2>From other colleges</h2><div class="card-grid">' + other_cards + '</div>'
        return render("discover", search_text=escape(search_text), listing_cards=cards, other_college_section=other_college_section)

    @app.get("/listings/<int:listing_id>")
    def listing_detail(listing_id):
        user = get_current_user()
        if user is None:
            return redirect("/profiles")
        if not is_valid_id(listing_id):
            return render("not_found"), 404
        listing = get_listing(listing_id)
        if listing is None:
            return render("not_found"), 404
        return render(
            "listing_detail",
            listing_icon=get_icon_for_category(listing["category"]),
            listing_title=escape(listing["title"]),
            listing_negotiable_badge=build_negotiable_badge(listing),
            listing_status=format_status(listing["status"]),
            listing_description=escape(listing["description"]),
            listing_category=escape(listing["category"]),
            listing_mode_text=build_mode_text(listing),
            listing_price_text=build_price_text(listing),
            listing_deposit=build_deposit_line(listing),
            listing_condition=escape(listing["condition"]),
            listing_pickup_area=escape(listing["pickup_area"]),
            owner_name=escape(listing["owner_name"]),
            availability_line=build_availability_line(listing),
            interest_section=build_interest_section(listing, user),
        )

    @app.get("/listings/new")
    def new_listing():
        user = get_current_user()
        if user is None:
            return redirect("/profiles")
        mode = request.args.get("mode", "")
        values = session.pop(FORM_SESSION_KEY, {})
        if len(values) == 0:
            values = empty_listing_form()
        if mode in ['sell', 'rent']:
            values['mode'] = mode
        return render("listing_form", listing_form_section=build_listing_form_section(values))

    @app.post("/listings/create")
    def create_listing_page():
        user = get_current_user()
        if user is None:
            return redirect("/profiles")
        if not is_valid_csrf(request.form):
            session[FORM_SESSION_KEY] = read_listing_form(request.form)
            flash("Invalid request. Please try again.")
            return listing_form_redirect(request.form)
        error = check_listing_form(request.form)
        if error != "":
            session[FORM_SESSION_KEY] = read_listing_form(request.form)
            flash(error)
            return listing_form_redirect(request.form)
        create_listing(request.form, user)
        session.pop(FORM_SESSION_KEY, None)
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
            active_cards = '<p class="empty-message">No available listings.</p>'
        if reserved_cards == "":
            reserved_cards = '<p class="empty-message">No reserved listings.</p>'
        if completed_cards == "":
            completed_cards = '<p class="empty-message">No completed listings.</p>'
        return render(
            "my_listings",
            active_listings=active_cards,
            reserved_listings=reserved_cards,
            completed_listings=completed_cards,
        )
