# check_flow.py
# Runs the whole profile-picker buy and rent flow with Flask test clients.
# Run with: python check_flow.py

import re
import sys

from app import app
from app.seed.run_seed import run_seed

CSRF_PATTERN = re.compile(r'name="csrf_token" value="([^"]+)"')


def check(condition, message):
    if condition is False:
        print('FAIL: ' + message)
        sys.exit(1)
    print('PASS: ' + message)


def get_csrf_token(client, path):
    html = client.get(path).get_data(as_text=True)
    match = CSRF_PATTERN.search(html)
    if match is None:
        return ''
    return match.group(1)


def sign_in(client, user_id):
    token = get_csrf_token(client, '/profiles')
    return client.post('/profiles/choose', data={'csrf_token': token, 'user_id': str(user_id)})


def body_of(client, path):
    return client.get(path).get_data(as_text=True)


def main():
    run_seed()
    recipient = app.test_client()
    owner = app.test_client()
    rent_owner = app.test_client()
    forged = app.test_client()

    check(app.test_client().get('/discover').status_code == 302, 'a. discover redirects when not signed in')
    check(app.test_client().get('/login').status_code == 404, 'a2. password login route is gone')
    check(app.test_client().get('/signup').status_code == 404, 'a3. password signup route is gone')

    forged_token = get_csrf_token(forged, '/profiles')
    forged.post('/profiles/choose', data={'csrf_token': forged_token, 'user_id': '999999999'})
    check(forged.get('/discover').status_code == 302, 'a4. forged profile id is rejected')

    no_csrf = app.test_client()
    no_csrf.post('/profiles/choose', data={'user_id': '1'})
    check(no_csrf.get('/discover').status_code == 302, 'a5. profile pick needs a CSRF token')

    check(sign_in(recipient, 1).status_code == 302, 'b. profile picker signs in')
    recipient_token = get_csrf_token(recipient, '/listings/2')
    check('Scientific calculator' in body_of(recipient, '/discover'), 'c. discover shows listing')
    search_body = recipient.get('/discover', query_string={'search': 'calculator'}).get_data(as_text=True)
    check('Scientific calculator' in search_body and 'LAN cable' not in search_body, 'd. search filters listings')
    xss_body = recipient.get('/discover', query_string={'search': '<script>alert(1)</script>'}).get_data(as_text=True)
    check('<script>' not in xss_body and '&lt;script&gt;' in xss_body, 'e. search text is escaped')

    bad_dates = recipient.post('/listings/2/interested', data={'csrf_token': recipient_token, 'rent_start': 'bad', 'rent_end': 'bad'})
    check(bad_dates.status_code == 302 and 'Enter valid rent start and end date and time.' in body_of(recipient, '/listings/2'), 'f. invalid rent datetime shows message')
    no_csrf_interest = recipient.post('/listings/2/interested', data={})
    check(no_csrf_interest.status_code == 302 and 'Invalid request. Please try again.' in body_of(recipient, '/listings/2'), 'g. interest needs a CSRF token')

    rent = recipient.post('/listings/2/interested', data={'csrf_token': recipient_token, 'quantity': '2', 'rent_start': '2026-12-20T09:00', 'rent_end': '2026-12-20T10:00'})
    check(rent.status_code == 302 and 'Quantity: 2' in body_of(recipient, '/my-records') and '₹20' in body_of(recipient, '/my-records'), 'h. hourly rent interest uses quantity')
    duplicate = recipient.post('/listings/2/interested', data={'csrf_token': recipient_token, 'quantity': '2', 'rent_start': '2026-12-20T09:00', 'rent_end': '2026-12-20T10:00'})
    check(duplicate.status_code == 302 and 'not available right now' in body_of(recipient, '/listings/2'), 'i. duplicate interest is blocked')

    buy = recipient.post('/listings/1/interested', data={'csrf_token': recipient_token, 'quantity': '3'})
    check(buy.status_code == 302 and 'Quantity: 3' in body_of(recipient, '/my-records'), 'j. buy interest uses quantity')

    bad_quantity = recipient.post('/listings/3/interested', data={'csrf_token': recipient_token, 'quantity': '0'})
    check(bad_quantity.status_code == 302 and 'Quantity must be a whole number of at least 1.' in body_of(recipient, '/listings/3'), 'j2. invalid quantity is rejected')

    missing_listing = recipient.get('/listings/999999')
    check(missing_listing.status_code == 404 and 'Listing not found' in missing_listing.get_data(as_text=True), 'j3. missing listing returns a real 404')

    check(sign_in(owner, 2).status_code == 302, 'k. wrong owner signs in')
    owner_token = get_csrf_token(owner, '/my-records')
    owner.post('/records/1/handed-over', data={'csrf_token': owner_token})
    check('Only the owner can mark an item as handed over.' in body_of(owner, '/my-records'), 'l. wrong owner blocked')

    check(sign_in(rent_owner, 3).status_code == 302, 'm. rent owner signs in')
    rent_token = get_csrf_token(rent_owner, '/my-records')
    rent_owner.post('/records/1/handed-over', data={'csrf_token': rent_token})
    rent_page = body_of(rent_owner, '/my-records')
    check('class="inline-form"' in rent_page and 'record-heading' in rent_page, 'n. record action classes are correct')
    rent_owner.post('/records/1/confirm', data={'csrf_token': rent_token})
    recipient.post('/records/1/confirm', data={'csrf_token': recipient_token})
    check('Completed.' in body_of(recipient, '/my-records'), 'o. rent record completes')

    owner.post('/records/2/handed-over', data={'csrf_token': owner_token})
    owner.post('/records/2/confirm', data={'csrf_token': owner_token})
    recipient.post('/records/2/confirm', data={'csrf_token': recipient_token})
    check('Completed' in body_of(recipient, '/listings/1'), 'p. buy record completes')

    bad_form = recipient.post('/listings/create', data={'csrf_token': recipient_token, 'title': 'Bad price field', 'description': 'Test', 'category': 'Lab', 'mode': 'rent', 'price': 'abc', 'rent_per_hour': '25', 'condition': 'Good', 'pickup_area': 'Lab block', 'available_from': '2026-12-20T09:00', 'available_to': '2026-12-20T11:00'})
    form_page = body_of(recipient, '/listings/new')
    check(bad_form.status_code == 302 and 'Enter a valid price.' in form_page, 'q. bad cross-mode price is rejected without a crash')
    check('value="Bad price field"' in form_page and '<option value="rent" selected>' in form_page, 'r. submitted form values are preserved')
    bad_date = recipient.post('/listings/create', data={'csrf_token': recipient_token, 'title': 'Unsafe date', 'description': 'Test', 'category': 'Lab', 'mode': 'rent', 'price': '', 'rent_per_hour': '25', 'condition': 'Good', 'pickup_area': 'Lab block', 'available_from': '<script>alert(1)</script>', 'available_to': '2026-12-20T11:00'})
    check(bad_date.status_code == 302 and 'Enter valid rent start and end date and time.' in body_of(recipient, '/listings/new'), 's. unsafe availability text is rejected')
    good_form = recipient.post('/listings/create', data={'csrf_token': recipient_token, 'title': 'Test hourly item', 'description': 'Test', 'category': 'Lab', 'mode': 'rent', 'price': '', 'rent_per_hour': '25', 'deposit_amount': '50', 'condition': 'Good', 'pickup_area': 'Lab block', 'available_from': '2026-12-20T09:00', 'available_to': '2026-12-20T11:00'})
    check(good_form.status_code == 302 and '₹25/hour' in recipient.get('/discover', query_string={'search': 'Test hourly item'}).get_data(as_text=True), 't. rent display is per hour')
    xss_form = recipient.post('/listings/create', data={'csrf_token': recipient_token, 'title': '<script>x</script>', 'description': 'Test', 'category': 'Lab', 'mode': 'sell', 'price': '10', 'rent_per_hour': '', 'condition': 'Good', 'pickup_area': 'Lab block', 'available_from': '', 'available_to': ''})
    xss_page = body_of(recipient, '/my-listings')
    check(xss_form.status_code == 302 and '<script>x</script>' not in xss_page and '&lt;script&gt;x&lt;/script&gt;' in xss_page, 'u. listing title is escaped')
    check('id="sell-fields"' in form_page and 'id="rent-fields"' in form_page, 'x. restored mode sections are present')
    check('function updateModeFields' in form_page, 'y. mode choice script is present')

    rent_form = body_of(recipient, '/listings/new?mode=rent')
    check('Price Negotiable' in rent_form and 'badge-negotiable' in rent_form, 'v. rent form shows the negotiable badge')
    sell_form = body_of(recipient, '/listings/new?mode=sell')
    check('Price Negotiable' in sell_form and 'badge-negotiable' in sell_form, 'w. sell form shows the negotiable badge')

    print('ALL CHECKS PASSED')


if __name__ == '__main__':
    main()
