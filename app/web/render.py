# app/web/render.py
# Fills {{tokens}} in the static HTML files of app/web/pages.
# Called by: every routes.py file
from html import escape
from pathlib import Path
import re
import secrets

from flask import get_flashed_messages
from flask import request
from flask import Response
from flask import session

from app.auth.service import get_current_user

PAGES_FOLDER = Path(__file__).parent / 'pages'
TOKEN_PATTERN = re.compile(r'\{\{([a-z_]+)\}\}')

MAX_AMOUNT = 1000000000
MAX_ID = 2147483647

# Shared numeric checks keep form values and URL IDs below SQLite-safe limits.


def is_ascii_digits(text):
    if text == '':
        return False
    for char in text:
        if char < '0' or char > '9':
            return False
    return True


def is_valid_amount(text):
    if not is_ascii_digits(text) or len(text) > 10:
        return False
    return int(text) <= MAX_AMOUNT


def is_valid_id(value):
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return value > 0 and value <= MAX_ID
    if not is_ascii_digits(value):
        return False
    return int(value) > 0 and int(value) <= MAX_ID


def read_page(page_name):
    return (PAGES_FOLDER / (page_name + '.html')).read_text(encoding='utf-8')


def build_error_message():
    html = ''
    for message in get_flashed_messages():
        html = html + '<p class="error-box">' + escape(message) + '</p>'
    return html


def build_current_user_name():
    user = get_current_user()
    if user is None:
        return escape('Not signed in.') + ' <a href="/login">Sign in</a> · <a href="/signup">Create account</a>'
    name = 'Signed in as ' + escape(user['name'])
    logout_form = '<form method="post" action="/logout" class="inline-form">'
    logout_form = logout_form + build_csrf_input()
    logout_form = logout_form + '<button class="button" type="submit">Logout</button></form>'
    return name + logout_form


def get_csrf_token():
    token = session.get('csrf_token', '')
    if token == '':
        token = secrets.token_hex(16)
        session['csrf_token'] = token
    return token


def build_csrf_input():
    return '<input type="hidden" name="csrf_token" value="' + escape(get_csrf_token()) + '">'


def noindex_response(html):
    return Response(html, headers={'X-Robots-Tag': 'noindex, nofollow'})


def is_valid_csrf(form):
    token = session.get('csrf_token', '')
    sent = form.get('csrf_token', '')
    if token == '' or sent == '':
        return False
    return secrets.compare_digest(token, sent)


def render(page_name, **tokens):
    html = read_page(page_name)
    if '{{header}}' in html:
        html = html.replace('{{header}}', read_page('header'))
    values = {}
    for key, value in tokens.items():
        values[key] = str(value)
    if '{{current_user_name}}' in html:
        values['current_user_name'] = build_current_user_name()
    if '{{error_message}}' in html:
        values['error_message'] = build_error_message()
    if '{{csrf_input}}' in html:
        values['csrf_input'] = build_csrf_input()
    if '{{page_title}}' in html and 'page_title' not in values:
        values['page_title'] = 'CampusLoop'
    if '{{page_description}}' in html and 'page_description' not in values:
        values['page_description'] = 'CampusLoop records agreements between students in the same college.'
    if '{{canonical_url}}' in html and 'canonical_url' not in values:
        values['canonical_url'] = escape(request.path)

    # Single pass so inserted values are never scanned as new tokens.
    def replace_token(match):
        key = match.group(1)
        if key in values:
            return values[key]
        return match.group(0)

    return TOKEN_PATTERN.sub(replace_token, html)
