# app/__init__.py
# Creates the Flask app and connects each feature's routes.
# Started by: flask --app app run --debug

from flask import Flask

from app.auth.service import is_valid_auth_provider
from app.config import SECRET_KEY

if not is_valid_auth_provider():
    raise RuntimeError('Unknown AUTH_PROVIDER in app/config.py.')

app = Flask(__name__)
app.secret_key = SECRET_KEY

from app.web import routes as web_routes
from app.auth import routes as auth_routes
from app.listings import routes as listing_routes
from app.transactions import routes as transaction_routes

web_routes.register_routes(app)
auth_routes.register_routes(app)
listing_routes.register_routes(app)
transaction_routes.register_routes(app)
