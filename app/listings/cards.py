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
    return text.replace("T", " ")


def build_price_text(listing):
    mode = listing["mode"]
    if mode == "sell":
        return "₹" + str(listing["price"])
    if mode == "rent":
        return "₹" + str(listing["rent_per_day"]) + "/day"
    if mode == "both":
        return "₹" + str(listing["price"]) + " or ₹" + str(listing["rent_per_day"]) + "/day"
    return ""


def build_mode_text(listing):
    mode = listing["mode"]
    if mode == "sell":
        return "For sale"
    if mode == "rent":
        return "For rent"
    if mode == "both":
        return "Sale or rent"
    return ""


def build_negotiable_badge(listing):
    if listing["negotiable"] == 1:
        return '<span class="badge badge-negotiable">Negotiable</span>'
    return ""


def build_listing_cards(listings):
    cards_html = ""
    for listing in listings:
        icon = get_icon_for_category(listing["category"])
        title = escape(listing["title"])
        condition = escape(listing["condition"])
        mode_text = build_mode_text(listing)
        price_text = build_price_text(listing)
        status = escape(listing["status"])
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


def build_type_options(listing):
    mode = listing["mode"]
    if mode == "sell":
        return '<option value="buy">Buy</option>'
    if mode == "rent":
        return '<option value="rent">Rent</option>'
    if mode == "both":
        return '<option value="buy">Buy</option><option value="rent">Rent</option>'
    return ""


def build_category_options():
    options = ""
    for name in CATEGORY_NAMES:
        options = options + '<option value="' + name + '">' + name + '</option>'
    return options


def build_condition_options():
    options = ""
    for name in CONDITION_NAMES:
        options = options + '<option value="' + name + '">' + name + '</option>'
    return options
