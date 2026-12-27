# app/web/routes.py
# Serves the home page and the styled 404 page.
# Called by: app/__init__.py
from app.web.render import render


def register_routes(app):
    @app.get('/')
    def home_page():
        return render('home', page_title='CampusLoop — Home', page_description='Buy, sell or rent items inside your college. CampusLoop only records agreements between students.')

    def page_not_found(error):
        return render('not_found', page_title='Page not found — CampusLoop', page_description='The page you asked for does not exist.', not_found_title='Page not found', not_found_message='The page you asked for does not exist or the link is not valid.'), 404

    app.register_error_handler(404, page_not_found)
