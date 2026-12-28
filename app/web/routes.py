# app/web/routes.py
# Serves the home page, health status, crawler files, and the styled 404 page.
# Called by: app/__init__.py
from html import escape

from flask import Response, flash, redirect, request

from app.web.render import render


def register_routes(app):
    @app.get('/')
    def home_page():
        return render('home', page_title='CampusLoop — Home', page_description='Buy, sell or rent items inside your college. CampusLoop only records agreements between students.')

    @app.get('/health')
    def health_check():
        return Response('ok\n', mimetype='text/plain')

    @app.get('/robots.txt')
    def robots_txt():
        base = escape(request.url_root.rstrip('/'))
        lines = ['User-agent: *', 'Disallow: /login', 'Disallow: /signup', 'Disallow: /logout', 'Disallow: /listings/new', 'Disallow: /listings/create', 'Disallow: /my-listings', 'Disallow: /my-records', 'Disallow: /records/', 'Disallow: /uploads/', 'Sitemap: ' + base + '/sitemap.xml']
        return Response('\n'.join(lines) + '\n', mimetype='text/plain')

    @app.get('/sitemap.xml')
    def sitemap_xml():
        base = escape(request.url_root.rstrip('/'))
        lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">', '  <url><loc>' + base + '/</loc></url>', '  <url><loc>' + base + '/discover</loc></url>', '</urlset>']
        return Response('\n'.join(lines) + '\n', mimetype='application/xml')

    def page_not_found(error):
        return render('not_found', page_title='Page not found — CampusLoop', page_description='The page you asked for does not exist.', not_found_title='Page not found', not_found_message='The page you asked for does not exist or the link is not valid.'), 404

    def request_too_large(error):
        if request.path == '/listings/create':
            flash('Photo must be 2 MB or smaller.')
            return redirect('/listings/new')
        return Response('Request body too large\n', status=413, mimetype='text/plain')

    app.register_error_handler(404, page_not_found)
    app.register_error_handler(413, request_too_large)
