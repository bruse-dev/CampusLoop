# app/listings/routes.py
# Listing routes (discover and related listing pages).
# Called by: app/__init__.py register_routes

from html import escape

from flask import flash, redirect, request, send_from_directory, session

from app.auth.service import get_current_user
from app.config import UPLOAD_FOLDER
from app.listings.cards import (build_availability_line, build_category_options,
                                build_condition_options, build_deposit_line,
                                build_filter_category_options,
                                build_filter_mode_options, build_listing_cards,
                                build_listing_photo, build_mode_options,
                                build_mode_text, build_negotiable_badge,
                                build_price_text, format_status,
                                get_icon_for_category)
from app.listings.repository import (get_listings_by_owner,
                                     get_listings_for_college)
from app.listings.service import (check_listing_form, check_listing_photo,
                                  create_listing, get_listing,
                                  save_listing_photo)
from app.web.render import (build_csrf_input, is_valid_csrf, is_valid_id,
                            noindex_response, render)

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


def build_listing_form_tokens(values):
    tokens = {}
    tokens['csrf_input'] = build_csrf_input()
    tokens['title_value'] = escape(values.get('title', ''))
    tokens['description_value'] = escape(values.get('description', ''))
    tokens['category_options'] = build_category_options(values.get('category', ''))
    tokens['mode_options'] = build_mode_options(values.get('mode', ''))
    tokens['price_value'] = escape(values.get('price', ''))
    tokens['rent_per_hour_value'] = escape(values.get('rent_per_hour', ''))
    tokens['deposit_value'] = escape(values.get('deposit_amount', ''))
    tokens['condition_options'] = build_condition_options(values.get('condition', ''))
    tokens['pickup_area_value'] = escape(values.get('pickup_area', ''))
    tokens['negotiable_label'] = '<span class="badge badge-negotiable">Price Negotiable</span>'
    tokens['negotiable_checked'] = ''
    if values.get('negotiable', '') == 'yes':
        tokens['negotiable_checked'] = ' checked'
    tokens['available_from_value'] = escape(values.get('available_from', ''))
    tokens['available_to_value'] = escape(values.get('available_to', ''))
    return tokens


def build_interest_section(listing, user):
    if listing["status"] != "available":
        return '<p class="empty-message">This item is not available right now.</p>'
    if listing["owner_id"] == user["id"]:
        return '<p class="empty-message">This is your own listing.</p>'
    rent_fields = ''
    if listing["mode"] == 'rent':
        rent_fields = '  <p>Choose the rent start and end within the available window.</p>\n'
        rent_fields = rent_fields + '  <p>Rent costs the listed hourly rate for each started hour.</p>\n'
        rent_fields = rent_fields + '  <div class="form-row"><label for="rent_start">Rent start</label><input type="datetime-local" id="rent_start" name="rent_start" required></div>\n'
        rent_fields = rent_fields + '  <div class="form-row"><label for="rent_end">Rent end</label><input type="datetime-local" id="rent_end" name="rent_end" required></div>'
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
            return redirect('/login')
        search_text = request.args.get("search", "").strip()
        category = request.args.get("category", "").strip()
        mode = request.args.get("mode", "").strip()
        listings = get_listings_for_college(user["college_id"], search_text, category, mode)
        cards = build_listing_cards(listings)
        empty_message = ""
        if cards == "":
            if search_text != "" or category != "" or mode != "":
                empty_message = '<p class="empty-message">No listings match your filters. Try a different search, category or mode.</p>'
            else:
                empty_message = '<p class="empty-message">No listings yet.</p>'
        return render("discover", page_title="Discover listings — CampusLoop", page_description="Browse items listed by students in your college.", canonical_url="/discover", search_text=escape(search_text), category_options=build_filter_category_options(category), mode_options=build_filter_mode_options(mode), listing_cards=cards, discover_empty_message=empty_message)

    @app.get("/listings/<int:listing_id>")
    def listing_detail(listing_id):
        user = get_current_user()
        if user is None:
            return redirect('/login')
        if not is_valid_id(listing_id):
            return render("not_found", page_title="Listing not found — CampusLoop", page_description="The listing you asked for does not exist.", not_found_title="Listing not found", not_found_message="The listing you asked for does not exist or the link is not valid."), 404
        listing = get_listing(listing_id)
        if listing is None:
            return render("not_found", page_title="Listing not found — CampusLoop", page_description="The listing you asked for does not exist.", not_found_title="Listing not found", not_found_message="The listing you asked for does not exist or the link is not valid."), 404
        return render(
            "listing_detail",
            page_title=escape(listing["title"]) + " — CampusLoop",
            page_description=escape(listing["description"][:160]),
            listing_icon=build_listing_photo(listing) or get_icon_for_category(listing["category"]),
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
            return redirect('/login')
        values = session.pop(FORM_SESSION_KEY, {})
        if len(values) == 0:
            values = empty_listing_form()
        mode = request.args.get("mode", "")
        if mode in ['sell', 'rent']:
            values['mode'] = mode
        return noindex_response(render("listing_form", page_title="Sell or rent an item — CampusLoop", page_description="Create a listing to sell or rent an item to students in your college.", **build_listing_form_tokens(values)))

    @app.post("/listings/create")
    def create_listing_page():
        user = get_current_user()
        if user is None:
            return redirect('/login')
        if not is_valid_csrf(request.form):
            session[FORM_SESSION_KEY] = read_listing_form(request.form)
            flash("Invalid request. Please try again.")
            return redirect("/listings/new")
        error = check_listing_form(request.form)
        if error != "":
            session[FORM_SESSION_KEY] = read_listing_form(request.form)
            flash(error)
            return redirect("/listings/new")
        photo = request.files.get('photo')
        photo_error = check_listing_photo(photo)
        if photo_error != '':
            session[FORM_SESSION_KEY] = read_listing_form(request.form)
            flash(photo_error)
            return redirect("/listings/new")
        photo_filename = save_listing_photo(photo)
        create_listing(request.form, user, photo_filename)
        session.pop(FORM_SESSION_KEY, None)
        return redirect("/my-listings")

    @app.get('/uploads/<path:filename>')
    def uploaded_photo(filename):
        user = get_current_user()
        if user is None:
            return redirect('/login')
        return send_from_directory(UPLOAD_FOLDER, filename)

    @app.get("/my-listings")
    def my_listings():
        user = get_current_user()
        if user is None:
            return redirect('/login')
        active = []
        reserved = []
        completed = []
        for listing in get_listings_by_owner(user["id"]):
            if listing["status"] == "available":
                active.append(listing)
            if listing["status"] == "reserved":
                reserved.append(listing)
            if listing["status"] == "completed":
                completed.append(listing)
        active_cards = build_listing_cards(active)
        reserved_cards = build_listing_cards(reserved)
        completed_cards = build_listing_cards(completed)
        active_message = ""
        reserved_message = ""
        completed_message = ""
        if active_cards == "":
            active_message = '<p class="empty-message">No available listings.</p>'
        if reserved_cards == "":
            reserved_message = '<p class="empty-message">No reserved listings.</p>'
        if completed_cards == "":
            completed_message = '<p class="empty-message">No completed listings.</p>'
        return noindex_response(render(
            "my_listings",
            page_title="My listings — CampusLoop",
            page_description="View your available, reserved and completed listings.",
            active_listings=active_cards,
            reserved_listings=reserved_cards,
            completed_listings=completed_cards,
            active_empty_message=active_message,
            reserved_empty_message=reserved_message,
            completed_empty_message=completed_message,
        ))
