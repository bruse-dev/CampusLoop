# app/web/render.py
# Fills {{tokens}} in the static HTML files of app/web/pages.
# Called by: every routes.py file
from html import escape
from pathlib import Path
from flask import get_flashed_messages
from app.auth.service import get_current_user
PAGES_FOLDER = Path(__file__).parent / 'pages'
def read_page(page_name):
    return (PAGES_FOLDER / (page_name + '.html')).read_text(encoding='utf-8')
def build_error_message():
    html = ''
    for message in get_flashed_messages():
        html = html + '<p class="error-box">' + escape(message) + '</p>'
    return html
def render(page_name, **tokens):
    html = read_page(page_name)
    if '{{header}}' in html:
        html = html.replace('{{header}}', read_page('header'))
    if '{{current_user_name}}' in html:
        user = get_current_user()
        name = 'Not signed in'
        if user is not None:
            name = escape(user['name'])
        html = html.replace('{{current_user_name}}', name)
    if '{{error_message}}' in html:
        html = html.replace('{{error_message}}', build_error_message())
    for key, value in tokens.items():
        html = html.replace('{{' + key + '}}', str(value))
    return html
