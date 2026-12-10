# show_page.py
# Prints a page so you can see which {{tokens}} it still expects.
# Run: python show_page.py discover
import sys
from app import app
from app.web.render import render
page_name = sys.argv[1]
with app.test_request_context():
    print(render(page_name))
