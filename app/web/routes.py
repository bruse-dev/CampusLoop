# app/web/routes.py
# Serves the home page and the styled 404 page.
# Called by: app/__init__.py
from app.web.render import render


def register_routes(app):
    @app.get('/')
    def home_page():
        return render('home')

    def page_not_found(error):
        return render('not_found', not_found_title='Page not found', not_found_message='The page you asked for does not exist or the link is not valid.'), 404

    app.register_error_handler(404, page_not_found)
