# app/transactions/routes.py
# Handles transaction actions like expressing interest.
# Called by: app/__init__.py

from flask import flash, redirect, request

from app.auth.service import get_current_user
from app.transactions.service import express_interest


def register_routes(app):
    @app.post('/listings/<int:listing_id>/interested')
    def interested_action(listing_id):
        user = get_current_user()
        if user is None:
            return redirect('/profiles')
        error = express_interest(listing_id, user, request.form)
        if error != '':
            flash(error)
            return redirect('/listings/' + str(listing_id))
        return redirect('/my-records')
