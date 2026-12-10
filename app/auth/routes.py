# app/auth/routes.py
# Handles profile picker sign-in pages.
# Called by: app/__init__.py

from html import escape

from flask import flash, redirect, request

from app.auth.service import get_profiles_for_picker, sign_in_user
from app.users.repository import get_user_by_id
from app.web.render import render


def register_routes(app):
    @app.get('/profiles')
    def profile_picker_page():
        buttons = ''
        for profile in get_profiles_for_picker():
            buttons = buttons + '<form method="post" action="/profiles/choose" class="inline-form">'
            buttons = buttons + '<input type="hidden" name="user_id" value="' + str(profile['id']) + '">'
            buttons = buttons + '<button class="button" type="submit">' + escape(profile['name']) + '</button> '
            buttons = buttons + '</form>'
        return render('profile_picker', profile_buttons=buttons)

    @app.post('/profiles/choose')
    def choose_profile():
        user_id = request.form.get('user_id', '')
        if not user_id.isdigit():
            flash('Please pick a profile.')
            return redirect('/profiles')
        user = get_user_by_id(int(user_id))
        if user is None:
            flash('Please pick a profile.')
            return redirect('/profiles')
        sign_in_user(int(user_id))
        return redirect('/discover')
