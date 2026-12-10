# app/transactions/routes.py
# Handles transaction actions like expressing interest and showing records.
# Called by: app/__init__.py

from flask import flash, redirect, request

from app.auth.service import get_current_user
from app.transactions.cards import build_record_boxes
from app.transactions.service import (confirm_completion, express_interest,
                                      get_my_records, mark_handed_over)
from app.web.render import render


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

    @app.get('/my-records')
    def my_records_page():
        user = get_current_user()
        if user is None:
            return redirect('/profiles')
        records = get_my_records(user['id'])
        owner_boxes = build_record_boxes(records['owner_records'], user['id'])
        recipient_boxes = build_record_boxes(records['recipient_records'], user['id'])
        if owner_boxes == '':
            owner_boxes = '<p class="empty-message">No records yet.</p>'
        if recipient_boxes == '':
            recipient_boxes = '<p class="empty-message">No records yet.</p>'
        return render('my_records', owner_records=owner_boxes, recipient_records=recipient_boxes)

    @app.post('/records/<int:record_id>/handed-over')
    def handed_over_action(record_id):
        user = get_current_user()
        if user is None:
            return redirect('/profiles')
        error = mark_handed_over(record_id, user)
        if error != '':
            flash(error)
        return redirect('/my-records')

    @app.post('/records/<int:record_id>/confirm')
    def confirm_action(record_id):
        user = get_current_user()
        if user is None:
            return redirect('/profiles')
        error = confirm_completion(record_id, user)
        if error != '':
            flash(error)
        return redirect('/my-records')
