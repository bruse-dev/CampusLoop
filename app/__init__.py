# app/__init__.py
# Creates the Flask app and connects each feature's routes.
# Started by: flask --app app run --debug

from flask import Flask

from app.config import MAX_PHOTO_BYTES, SECRET_KEY, SESSION_COOKIE_SECURE
from app.db import create_tables

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = SESSION_COOKIE_SECURE
app.config['MAX_CONTENT_LENGTH'] = MAX_PHOTO_BYTES
create_tables()

from app.web import routes as web_routes
from app.auth import routes as auth_routes
from app.listings import routes as listing_routes
from app.transactions import routes as transaction_routes

web_routes.register_routes(app)
auth_routes.register_routes(app)
listing_routes.register_routes(app)
transaction_routes.register_routes(app)
