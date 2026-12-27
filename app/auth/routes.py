# app/auth/routes.py
# Handles password sign-in, registration and sign-out routes.
# Called by: app/__init__.py

from flask import flash, redirect, request

from app.auth.service import authenticate_user, register_user, sign_in_user, sign_out_user
from app.web.render import is_valid_csrf, noindex_response, render


def register_routes(app):
    @app.get('/login')
    def login_page():
        return noindex_response(render('login', page_title='Sign in — CampusLoop', page_description='Sign in with your college email and password to use CampusLoop.'))

    @app.post('/login')
    def login_action():
        if not is_valid_csrf(request.form):
            flash('Invalid request. Please try again.')
            return redirect('/login')
        user = authenticate_user(request.form.get('email', ''), request.form.get('password', ''))
        if user is None:
            flash('Invalid email or password.')
            return redirect('/login')
        sign_in_user(user['id'])
        return redirect('/discover')

    @app.get('/signup')
    def signup_page():
        return noindex_response(render('signup', page_title='Create an account — CampusLoop', page_description='Create a CampusLoop account with your college email and a password.'))

    @app.post('/signup')
    def signup_action():
        if not is_valid_csrf(request.form):
            flash('Invalid request. Please try again.')
            return redirect('/signup')
        user_id, error = register_user(request.form)
        if error != '':
            flash(error)
            return redirect('/signup')
        sign_in_user(user_id)
        return redirect('/discover')

    @app.post('/logout')
    def logout_action():
        if not is_valid_csrf(request.form):
            flash('Invalid request. Please try again.')
            return redirect('/login')
        sign_out_user()
        return redirect('/login')
