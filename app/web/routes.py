# app/web/routes.py
# Serves the home page.
# Called by: app/__init__.py
from app.web.render import render
def register_routes(app):
    @app.get('/')
    def home_page():
        return render('home')
