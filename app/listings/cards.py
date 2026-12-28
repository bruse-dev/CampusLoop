# app/listings/cards.py
# Build HTML fragments for listing cards and display helpers.
# Called by: app/listings/routes.py, app/listings/service helpers if needed

from html import escape

from app.listings.service import CATEGORY_NAMES
from app.listings.service import CONDITION_NAMES

CATEGORY_ICONS = {
    "Electronics": "🔌", "Lab": "🧪", "Drawing": "📐", "Clothing": "👕",
    "Room": "🛏️", "Events": "🎭", "Other": "📦",
}


def get_icon_for_category(category):
    if category in CATEGORY_ICONS:
        return CATEGORY_ICONS[category]
    return "📦"


def format_datetime(text):
    if text == "":
        return "-"
    # Escape before display so stored date text cannot inject HTML.
    return escape(text.replace("T", " "))


def build_price_text(listing):
    mode = listing["mode"]
    if mode == "sell":
        return "₹" + str(listing["price"])
    if mode == "rent":
        return "₹" + str(listing["rent_per_hour"]) + "/hour"
    return ""


def build_mode_text(listing):
    mode = listing["mode"]
    if mode == "sell":
        return "For sale"
    if mode == "rent":
        return "For rent"
    return ""


def format_status(text):
    if text == 'available':
        return 'Available'
    if text == 'reserved':
        return 'Reserved'
    if text == 'completed':
        return 'Completed'
    return escape(text)


def build_deposit_line(listing):
    amount = listing['deposit_amount_recorded']
    if amount == 0:
        return ''
    return '\n  <p><b>Deposit (information only):</b> ₹' + str(amount) + '</p>'


def build_availability_line(listing):
    if listing['mode'] != 'rent':
        return ''
    if listing['available_from'] == '' or listing['available_to'] == '':
        return ''
    start_text = format_datetime(listing['available_from'])
    end_text = format_datetime(listing['available_to'])
    return '\n  <p><b>Available:</b> ' + start_text + ' to ' + end_text + '</p>'


def build_negotiable_badge(listing):
    if listing["negotiable"] == 1:
        return '<span class="badge badge-negotiable">Negotiable</span>'
    return ""


def build_listing_photo(listing):
    if listing['photo_filename'] == '':
        return ''
    return '<img class="listing-photo" src="/uploads/' + escape(listing['photo_filename']) + '" alt="' + escape(listing['title']) + '">'


def build_listing_cards(listings):
    cards_html = ""
    for listing in listings:
        icon = get_icon_for_category(listing["category"])
        photo_html = build_listing_photo(listing)
        if photo_html != '':
            icon = photo_html
        title = escape(listing["title"])
        condition = escape(listing["condition"])
        mode_text = build_mode_text(listing)
        price_text = build_price_text(listing)
        status = format_status(listing["status"])
        card = '<a class="card" href="/listings/' + str(listing["id"]) + '">'
        card = card + '<div class="card-icon">' + icon + '</div>'
        card = card + '<h3 class="card-title">' + title + '</h3>'
        card = card + '<p class="card-meta">' + condition + " · " + mode_text + " · " + price_text + '</p>'
        card = card + build_negotiable_badge(listing)
        card = card + '<span class="badge badge-status">' + status + '</span>'
        card = card + '</a>'
        cards_html = cards_html + card
    if cards_html == "":
        return ""
    return cards_html


def build_option(value, label, selected):
    if value == selected:
        return '<option value="' + escape(value) + '" selected>' + escape(label) + '</option>'
    return '<option value="' + escape(value) + '">' + escape(label) + '</option>'


def build_mode_options(selected=''):
    options = '<option value="">Choose sell or rent</option>'
    options = options + build_option('sell', 'Sell', selected)
    options = options + build_option('rent', 'Rent', selected)
    return options


def build_category_options(selected=''):
    options = '<option value="">Choose a category</option>'
    for name in CATEGORY_NAMES:
        options = options + build_option(name, name, selected)
    return options


def build_filter_mode_options(selected=''):
    options = '<option value="">All modes</option>'
    options = options + build_option('sell', 'Sell', selected)
    options = options + build_option('rent', 'Rent', selected)
    return options


def build_filter_category_options(selected=''):
    options = '<option value="">All categories</option>'
    for name in CATEGORY_NAMES:
        options = options + build_option(name, name, selected)
    return options


def build_condition_options(selected=''):
    options = '<option value="">Choose a condition</option>'
    for name in CONDITION_NAMES:
        options = options + build_option(name, name, selected)
    return options
