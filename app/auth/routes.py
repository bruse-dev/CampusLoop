# app/auth/routes.py
# Handles the profile picker sign-in and sign-out routes.
# Called by: app/__init__.py

from html import escape

from flask import flash, redirect, request

from app.auth.service import get_profiles_for_picker, sign_in_user, sign_out_user
from app.config import DEMO_COLLEGE_ID
from app.users.repository import get_user_by_id
from app.web.render import build_csrf_input, is_valid_csrf, is_valid_id, noindex_response, render


def register_routes(app):
    @app.get('/profiles')
    def profile_picker_page():
        buttons = ''
        csrf_input = build_csrf_input()
        for profile in get_profiles_for_picker():
            buttons = buttons + '<form method="post" action="/profiles/choose" class="inline-form">'
            buttons = buttons + csrf_input
            buttons = buttons + '<input type="hidden" name="user_id" value="' + str(profile['id']) + '">'
            buttons = buttons + '<button class="button" type="submit">' + escape(profile['name']) + '</button> '
            buttons = buttons + '</form>'
        if buttons == '':
            buttons = '<p class="empty-message">No profiles yet.</p>'
        return noindex_response(render('profile_picker', page_title='Pick your profile — CampusLoop', page_description='Choose a student profile to use the CampusLoop demo.', profile_buttons=buttons))

    @app.post('/profiles/choose')
    def choose_profile():
        if not is_valid_csrf(request.form):
            flash('Invalid request. Please try again.')
            return redirect('/profiles')
        user_id = request.form.get('user_id', '')
        if not is_valid_id(user_id):
            flash('Please pick a profile.')
            return redirect('/profiles')
        user = get_user_by_id(int(user_id))
        if user is None or user['college_id'] != DEMO_COLLEGE_ID:
            flash('Please pick a profile.')
            return redirect('/profiles')
        sign_in_user(int(user_id))
        return redirect('/discover')

    @app.post('/profiles/logout')
    def logout_action():
        if not is_valid_csrf(request.form):
            flash('Invalid request. Please try again.')
            return redirect('/profiles')
        sign_out_user()
        return redirect('/profiles')
