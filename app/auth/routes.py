# app/auth/routes.py
# Handles profile picker and password sign-in pages.
# Called by: app/__init__.py

from html import escape

from flask import flash, redirect, request

from app.auth.service import (get_login_url, get_profiles_for_picker, login_user,
                              register_user, sign_in_user, sign_out_user)
from app.config import AUTH_PROVIDER
from app.users.repository import get_user_by_id
from app.web.render import render


def register_routes(app):
    @app.get('/profiles')
    def profile_picker_page():
        if AUTH_PROVIDER != 'profile_picker':
            return redirect('/login')
        buttons = ''
        for profile in get_profiles_for_picker():
            buttons = buttons + '<form method="post" action="/profiles/choose" class="inline-form">'
            buttons = buttons + '<input type="hidden" name="user_id" value="' + str(profile['id']) + '">'
            buttons = buttons + '<button class="button" type="submit">' + escape(profile['name']) + '</button> '
            buttons = buttons + '</form>'
        return render('profile_picker', profile_buttons=buttons)

    @app.post('/profiles/choose')
    def choose_profile():
        if AUTH_PROVIDER != 'profile_picker':
            return redirect('/login')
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

    @app.get('/login')
    def login_page():
        return render('login')

    @app.post('/login')
    def login_submit():
        error = login_user(request.form)
        if error != '':
            flash(error)
            return redirect('/login')
        return redirect('/discover')

    @app.get('/signup')
    def signup_page():
        return render('signup')

    @app.post('/signup')
    def signup_submit():
        error = register_user(request.form)
        if error != '':
            flash(error)
            return redirect('/signup')
        return redirect('/login')

    @app.post('/logout')
    def logout():
        sign_out_user()
        return redirect(get_login_url())
