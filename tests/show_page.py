# tests/show_page.py
# Prints a page so you can see which {{tokens}} it still expects.
# Run: python -m tests.show_page discover

import re
import sys

from app import app
from app.web.render import render


def main():
    if len(sys.argv) != 2:
        print('Usage: python -m tests.show_page <page_name>')
        return
    page_name = sys.argv[1]
    if re.fullmatch(r'[a-z_]+', page_name) is None:
        print('Invalid page name. Use lowercase letters and underscores only.')
        return
    sys.stdout.reconfigure(encoding='utf-8')
    with app.test_request_context():
        print(render(page_name))


if __name__ == '__main__':
    main()
