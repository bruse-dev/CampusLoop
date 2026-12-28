# tests/check_flow.py
# Runs the whole password sign-in buy and rent flow with Flask test clients,
# then extra checks for signup, logout, CSRF, record rules, double reservation and form rules.
# Run with: python -m tests.check_flow

import io
import re
import sys

from app import app
from app.config import MAX_PHOTO_BYTES
from app.db import create_tables
from app.listings.repository import get_listings_by_owner
from app.seed.run_seed import run_seed
from app.transactions.repository import (confirm_participant, get_records_for_owner,
                                          insert_record_and_reserve_listing)

CSRF_PATTERN = re.compile(r'name="csrf_token" value="([^"]+)"')
DEMO_EMAILS = ['aarav@collegea.example', 'diya@collegea.example',
               'kabir@collegea.example', 'meera@collegea.example',
               'rohan@collegea.example']
DEMO_PASSWORD = 'campus123'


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
    token = get_csrf_token(client, '/login')
    return client.post('/login', data={'csrf_token': token,
                                       'email': DEMO_EMAILS[user_id - 1],
                                       'password': DEMO_PASSWORD})


def body_of(client, path):
    return client.get(path).get_data(as_text=True)


def main():
    run_seed()
    recipient = app.test_client()
    owner = app.test_client()
    rent_owner = app.test_client()
    forged = app.test_client()

    check(app.test_client().get('/discover').status_code == 302, 'a. discover redirects when not signed in')
    check(app.test_client().get('/login').status_code == 200, 'a2. login page loads')
    check(app.test_client().get('/signup').status_code == 200, 'a3. signup page loads')
    health = app.test_client().get('/health')
    check(health.status_code == 200 and health.get_data(as_text=True).strip() == 'ok', 'a6. health endpoint reports ok')

    forged_token = get_csrf_token(forged, '/login')
    forged.post('/login', data={'csrf_token': forged_token, 'email': DEMO_EMAILS[0], 'password': 'wrong-password'})
    check(forged.get('/discover').status_code == 302, 'a4. wrong password is rejected')

    no_csrf = app.test_client()
    no_csrf.post('/login', data={'email': DEMO_EMAILS[0], 'password': DEMO_PASSWORD})
    check(no_csrf.get('/discover').status_code == 302, 'a5. login needs a CSRF token')

    check(sign_in(recipient, 1).status_code == 302, 'b. password sign-in succeeds')
    recipient_token = get_csrf_token(recipient, '/listings/2')
    check('Scientific calculator' in body_of(recipient, '/discover'), 'c. discover shows listing')
    discover_page = body_of(recipient, '/discover')
    check('<title>Discover listings — CampusLoop</title>' in discover_page and 'name="description"' in discover_page, 'c2. discover has a page title and description')
    check(recipient.get('/discover').headers.get('X-Robots-Tag') is None, 'c3. discover stays indexable')
    detail_page = body_of(recipient, '/listings/1')
    check('itemscope itemtype="https://schema.org/Product"' in detail_page and 'itemprop="name"' in detail_page and 'itemprop="description"' in detail_page, 'c4. listing detail carries plain-HTML microdata')
    private_paths = ['/login', '/signup', '/listings/new', '/my-listings', '/my-records']
    private_headers = [recipient.get(path).headers.get('X-Robots-Tag') for path in private_paths]
    check(all(tag == 'noindex, nofollow' for tag in private_headers), 'c5. private pages send noindex, nofollow')
    search_body = recipient.get('/discover', query_string={'search': 'calculator'}).get_data(as_text=True)
    check('Scientific calculator' in search_body and 'LAN cable' not in search_body, 'd. search filters listings')
    check('<link rel="canonical" href="/discover">' in search_body and '<meta property="og:title" content="Discover listings — CampusLoop">' in search_body and '<meta name="twitter:card" content="summary">' in search_body, 'd2. search results canonicalise to /discover and carry social metadata')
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
    unknown_route = recipient.get('/no-such-page')
    check(unknown_route.status_code == 404 and 'Page not found' in unknown_route.get_data(as_text=True) and 'CampusLoop' in unknown_route.get_data(as_text=True), 'j4. unknown routes show the styled 404 page')
    check('Back to campus listings' in missing_listing.get_data(as_text=True) and '<h1>Listing not found</h1>' in missing_listing.get_data(as_text=True), 'j5. not found page has descriptive link and one h1')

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

    check_home_and_logout()
    check_missing_csrf_on_posts()
    check_confirm_rules()
    check_interest_rules()
    check_double_reservation()
    check_listing_form_rules()
    check_date_rules()
    check_signup_rules()
    check_persistence()
    check_cancel_rules()
    check_discover_filters()
    check_interest_message_rules()
    check_listing_photo_rules()
    check_stylesheets_load()

    print('ALL CHECKS PASSED')


def sign_in_new_client(user_id):
    client = app.test_client()
    sign_in(client, user_id)
    return client


def make_buy_record(recipient_id, listing_id):
    # The recipient asks to buy one item, which creates a record.
    recipient = sign_in_new_client(recipient_id)
    token = get_csrf_token(recipient, '/listings/' + str(listing_id))
    recipient.post('/listings/' + str(listing_id) + '/interested', data={'csrf_token': token, 'quantity': '1'})
    return recipient


def check_home_and_logout():
    run_seed()
    home = app.test_client().get('/')
    check(home.status_code == 200 and 'CampusLoop' in home.get_data(as_text=True), 'z1. home page loads without signing in')
    check('<title>CampusLoop — Home</title>' in home.get_data(as_text=True) and 'name="description"' in home.get_data(as_text=True), 'z1b. home has a page title and description')
    check(home.get_data(as_text=True).count('<h1>') == 1 and '<h2>1. Browse</h2>' in home.get_data(as_text=True), 'z1c. home heading hierarchy has h1 then h2')
    robots = app.test_client().get('/robots.txt')
    check(robots.status_code == 200 and 'Disallow: /my-records' in robots.get_data(as_text=True), 'z1d. robots.txt disallows private pages')
    sitemap = app.test_client().get('/sitemap.xml')
    sitemap_body = sitemap.get_data(as_text=True)
    check(sitemap.status_code == 200 and '<loc>' in sitemap_body and '/my-records' not in sitemap_body, 'z1e. sitemap.xml lists only public pages')
    client = sign_in_new_client(1)
    client.post('/logout', data={})
    check(client.get('/discover').status_code == 200, 'z2. logout needs a CSRF token')
    token = get_csrf_token(client, '/discover')
    client.post('/logout', data={'csrf_token': token})
    check(client.get('/discover').status_code == 302, 'z3. logout with a CSRF token signs the user out')


def check_missing_csrf_on_posts():
    run_seed()
    client = sign_in_new_client(1)
    client.post('/listings/create', data={'title': 'No token listing', 'description': 'Test', 'category': 'Lab', 'mode': 'sell', 'price': '10', 'condition': 'Good', 'pickup_area': 'Lab block'})
    search = client.get('/discover', query_string={'search': 'No token listing'}).get_data(as_text=True)
    check('card-title">No token listing' not in search, 'z4. create listing needs a CSRF token')
    recipient = make_buy_record(1, 4)
    owner = sign_in_new_client(5)
    owner.post('/records/1/handed-over', data={})
    owner_page = body_of(owner, '/my-records')
    check('Invalid request. Please try again.' in owner_page and 'Status: Interested' in owner_page, 'z5. handover needs a CSRF token')
    owner.post('/records/1/handed-over', data={'csrf_token': get_csrf_token(owner, '/my-records')})
    recipient.post('/records/1/confirm', data={})
    recipient_page = body_of(recipient, '/my-records')
    check('Invalid request. Please try again.' in recipient_page and 'Recipient confirmed: no' in recipient_page, 'z6. confirm needs a CSRF token')


def check_confirm_rules():
    run_seed()
    recipient = make_buy_record(1, 4)
    owner = sign_in_new_client(5)
    owner_token = get_csrf_token(owner, '/my-records')
    owner.post('/records/1/confirm', data={'csrf_token': owner_token})
    check('Handover must happen before confirming.' in body_of(owner, '/my-records'), 'z7. confirm before handover is blocked')
    owner.post('/records/1/handed-over', data={'csrf_token': owner_token})
    stranger = sign_in_new_client(2)
    stranger.post('/records/1/confirm', data={'csrf_token': get_csrf_token(stranger, '/discover')})
    check('You are not part of this record.' in body_of(stranger, '/my-records'), 'z8. a stranger cannot confirm a record')
    owner.post('/records/1/confirm', data={'csrf_token': owner_token})
    owner.post('/records/1/confirm', data={'csrf_token': owner_token})
    check('You already confirmed.' in body_of(owner, '/my-records'), 'z9. confirming twice is blocked')
    make_buy_record(1, 6)
    check(confirm_participant(2, 1, '2026-12-20T09:00:00') == 'not_ready', 'z10. confirm on a record that is not handed over is refused')


def check_interest_rules():
    run_seed()
    owner = sign_in_new_client(5)
    owner.post('/listings/4/interested', data={'csrf_token': get_csrf_token(owner, '/listings/4'), 'quantity': '1'})
    check('You cannot request your own listing.' in body_of(owner, '/listings/4'), 'z11. owner cannot ask for their own listing')
    recipient = sign_in_new_client(1)
    token = get_csrf_token(recipient, '/listings/5')
    recipient.post('/listings/5/interested', data={'csrf_token': token, 'quantity': '1', 'rent_start': '2026-12-21T10:00', 'rent_end': '2026-12-21T09:00'})
    check('Rent end must be after rent start.' in body_of(recipient, '/listings/5'), 'z12. rent end before rent start is rejected')
    recipient.post('/listings/5/interested', data={'csrf_token': token, 'quantity': '1', 'rent_start': '2026-12-01T09:00', 'rent_end': '2026-12-01T10:00'})
    check('Rent dates must be inside the available window.' in body_of(recipient, '/listings/5'), 'z13. rent outside the available window is rejected')
    missing = recipient.post('/listings/999999/interested', data={'csrf_token': token, 'quantity': '1'})
    check(missing.status_code == 302 and 'Listing not found.' in body_of(recipient, '/discover'), 'z14. interest in a missing listing is rejected')


def check_double_reservation():
    run_seed()
    first = insert_record_and_reserve_listing(6, 3, 1, 'buy', 1, 200, '', '', 0, '2026-12-20T09:00:00')
    second = insert_record_and_reserve_listing(6, 3, 2, 'buy', 1, 200, '', '', 0, '2026-12-20T09:05:00')
    check(first > 0 and second == 0, 'z15. a listing can be reserved only once')
    check(len(get_records_for_owner(3)) == 1, 'z16. the refused reservation left no record behind')


def submit_listing(client, changes):
    form = {'title': 'Rule test', 'description': 'Test', 'category': 'Lab', 'mode': 'sell', 'price': '10', 'rent_per_hour': '', 'deposit_amount': '', 'condition': 'Good', 'pickup_area': 'Lab block', 'available_from': '', 'available_to': ''}
    for key in changes:
        form[key] = changes[key]
    form['csrf_token'] = get_csrf_token(client, '/listings/new')
    return client.post('/listings/create', data=form)


def check_listing_form_rules():
    run_seed()
    client = sign_in_new_client(1)
    rent = {'mode': 'rent', 'price': '', 'rent_per_hour': '20', 'deposit_amount': '50', 'available_from': '2026-12-20T09:00', 'available_to': '2026-12-20T11:00'}
    cases = [
        ({'title': ''}, 'Title, description and pickup area are required.'),
        ({'category': 'Nope'}, 'Choose a category.'),
        ({'condition': 'Nope'}, 'Choose a condition.'),
        ({'mode': ''}, 'Choose sell or rent.'),
        ({'price': ''}, 'Enter a price for selling.'),
        ({'rent_per_hour': 'x'}, 'Enter a valid rent per hour.'),
        ({'deposit_amount': 'x'}, 'Deposit must be a number.'),
    ]
    for changes, message in cases:
        submit_listing(client, changes)
        check(message in body_of(client, '/listings/new'), 'z17. sell form rejects: ' + message)
    rent_cases = [
        ({'rent_per_hour': ''}, 'Enter a rent per hour.'),
        ({'available_to': '2026-12-20T08:00'}, 'Available to must be after available from.'),
        ({'deposit_amount': ''}, 'Enter a deposit for renting.'),
    ]
    for changes, message in rent_cases:
        merged = dict(rent)
        for key in changes:
            merged[key] = changes[key]
        submit_listing(client, merged)
        check(message in body_of(client, '/listings/new'), 'z18. rent form rejects: ' + message)


def rent_dates_are_accepted(client, start_text, end_text):
    changes = {'mode': 'rent', 'price': '', 'rent_per_hour': '20', 'deposit_amount': '50', 'available_from': start_text, 'available_to': end_text}
    response = submit_listing(client, changes)
    return response.headers['Location'].endswith('/my-listings')


def check_date_rules():
    run_seed()
    client = sign_in_new_client(1)
    check(rent_dates_are_accepted(client, '2028-02-29T09:00', '2028-03-01T09:00'), 'z19. 29 February 2028 is a real date')
    check(rent_dates_are_accepted(client, '2000-02-29T09:00', '2000-03-01T09:00'), 'z20. 29 February 2000 is a real date')
    check(rent_dates_are_accepted(client, '2027-02-29T09:00', '2027-03-01T09:00') is False, 'z21. 29 February 2027 is not a real date')
    check(rent_dates_are_accepted(client, '2100-02-29T09:00', '2100-03-01T09:00') is False, 'z22. 29 February 2100 is not a real date')
    check(rent_dates_are_accepted(client, '2026-04-31T09:00', '2026-05-01T09:00') is False, 'z23. 31 April is not a real date')


def check_cancel_rules():
    run_seed()
    recipient = make_buy_record(1, 1)
    owner = sign_in_new_client(2)
    outsider = sign_in_new_client(4)
    owner_record = get_records_for_owner(2)[0]
    record_id = str(owner_record['id'])
    owner_token = get_csrf_token(owner, '/my-records')
    outsider.post('/records/' + record_id + '/cancel', data={'csrf_token': get_csrf_token(outsider, '/my-records')})
    check('You are not part of this record.' in body_of(outsider, '/my-records'), 'z31. only a participant can cancel')
    owner.post('/records/' + record_id + '/cancel', data={})
    check(get_records_for_owner(2)[0]['status'] == 'interested', 'z32. cancel needs a CSRF token')
    recipient.post('/records/' + record_id + '/cancel', data={'csrf_token': get_csrf_token(recipient, '/my-records')})
    cancelled = get_records_for_owner(2)[0]
    check(cancelled['status'] == 'cancelled', 'z33. recipient can cancel an interested record')
    detail = body_of(owner, '/listings/1')
    check('badge-status">Available<' in detail, 'z34. cancelled request makes the listing available again')
    again = make_buy_record(4, 1)
    check('Scientific calculator' in body_of(again, '/my-records'), 'z35. another user can request after cancellation')
    new_record = get_records_for_owner(2)[0]
    owner.post('/records/' + str(new_record['id']) + '/handed-over', data={'csrf_token': owner_token})
    owner.post('/records/' + str(new_record['id']) + '/cancel', data={'csrf_token': get_csrf_token(owner, '/my-records')})
    check('Only an interested record can be cancelled.' in body_of(owner, '/my-records'), 'z36. handed-over record cannot be cancelled')


def check_signup_rules():
    run_seed()
    client = app.test_client()
    form = {'name': 'New Student', 'email': 'new@collegea.example', 'password': 'password123'}
    client.post('/signup', data=form)
    check(client.get('/discover').status_code == 302, 'z25. signup needs a CSRF token')

    token = get_csrf_token(client, '/signup')
    client.post('/signup', data=dict(form, csrf_token=token, password='short'))
    check('Password must be at least 8 characters.' in body_of(client, '/signup'), 'z26. short password is rejected')

    token = get_csrf_token(client, '/signup')
    client.post('/signup', data=dict(form, csrf_token=token))
    check(client.get('/discover').status_code == 200, 'z27. signup creates an account and signs in')

    token = get_csrf_token(client, '/discover')
    client.post('/logout', data={'csrf_token': token})
    again = app.test_client()
    token = get_csrf_token(again, '/login')
    again.post('/login', data={'csrf_token': token, 'email': form['email'], 'password': form['password']})
    check(again.get('/discover').status_code == 200, 'z28. the new account can sign in again')

    dupe = app.test_client()
    token = get_csrf_token(dupe, '/signup')
    dupe.post('/signup', data=dict(form, csrf_token=token))
    check('That email is already registered.' in body_of(dupe, '/signup'), 'z29. duplicate email is rejected')


def check_persistence():
    run_seed()
    client = app.test_client()
    form = {'name': 'Persist User', 'email': 'persist@collegea.example', 'password': 'password123'}
    token = get_csrf_token(client, '/signup')
    client.post('/signup', data=dict(form, csrf_token=token))
    create_tables()
    again = app.test_client()
    token = get_csrf_token(again, '/login')
    again.post('/login', data={'csrf_token': token, 'email': form['email'], 'password': form['password']})
    check(again.get('/discover').status_code == 200, 'z30. startup create_tables keeps existing accounts')


def check_discover_filters():
    run_seed()
    client = sign_in_new_client(1)
    sell_page = body_of(client, '/discover?mode=sell')
    check('Scientific calculator' in sell_page and 'Mini drafter' in sell_page and 'LAN cable' not in sell_page, 'z37. discover mode=sell shows only sell listings')
    rent_page = body_of(client, '/discover?mode=rent')
    check('LAN cable' in rent_page and 'Lab coat' in rent_page and 'Scientific calculator' not in rent_page, 'z38. discover mode=rent shows only rent listings')
    cat_page = body_of(client, '/discover?category=Electronics')
    check('Scientific calculator' in cat_page and 'LAN cable' in cat_page and 'Lab coat' not in cat_page, 'z39. discover category filter shows only matching category')
    both_page = body_of(client, '/discover?category=Electronics&mode=rent')
    check('LAN cable' in both_page and 'Scientific calculator' not in both_page, 'z40. discover category and mode filters work together')
    search_filter = body_of(client, '/discover?search=cable&mode=sell')
    check('No listings match your filters' in search_filter, 'z41. discover search and mode filter narrow results')
    selected_page = body_of(client, '/discover?category=Electronics&mode=rent')
    check('value="Electronics" selected' in selected_page and 'value="rent" selected' in selected_page, 'z42. discover filter selects keep the chosen values')


def check_interest_message_rules():
    run_seed()
    buyer = sign_in_new_client(1)
    owner = sign_in_new_client(5)
    detail = body_of(buyer, '/listings/4')
    check('Safety note:' in detail and 'name="message"' in detail, 'z43. listing detail and interest form show the safety note and optional message field')
    token = get_csrf_token(buyer, '/listings/4')
    message = '<script>alert(1)</script> Meet after 5 pm'
    buyer.post('/listings/4/interested', data={'csrf_token': token, 'quantity': '1', 'message': message})
    recipient_records = body_of(buyer, '/my-records')
    owner_records = body_of(owner, '/my-records')
    check('&lt;script&gt;alert(1)&lt;/script&gt; Meet after 5 pm' in recipient_records and '<script>alert(1)</script>' not in owner_records, 'z44. interest message is stored and escaped on My records')
    check('Message:' in owner_records, 'z45. owner sees the optional interest message')
    second = sign_in_new_client(4)
    long_token = get_csrf_token(second, '/listings/6')
    second.post('/listings/6/interested', data={'csrf_token': long_token, 'quantity': '1', 'message': 'x' * 301})
    check('Message must be 300 characters or fewer.' in body_of(second, '/listings/6'), 'z46. overly long interest message is rejected')
    check('badge-status">Available<' in body_of(second, '/listings/6'), 'z47. rejected long message does not reserve the listing')


def base_photo_listing_form(title):
    return {'title': title, 'description': 'Photo test item', 'category': 'Electronics', 'mode': 'sell',
            'price': '500', 'rent_per_hour': '', 'deposit_amount': '', 'condition': 'Good',
            'pickup_area': 'Library gate', 'available_from': '', 'available_to': ''}


def check_listing_photo_rules():
    run_seed()
    client = sign_in_new_client(1)
    png_bytes = b'\x89PNG\r\n\x1a\n' + b'\x00' * 100
    form = base_photo_listing_form('Photo camera')
    form['photo'] = (io.BytesIO(png_bytes), 'camera.png')
    token = get_csrf_token(client, '/listings/new')
    response = client.post('/listings/create', data=dict(form, csrf_token=token), content_type='multipart/form-data')
    owned = get_listings_by_owner(1)
    saved = None
    for item in owned:
        if item['title'] == 'Photo camera':
            saved = item
    detail = body_of(client, '/listings/' + str(saved['id']))
    check(response.status_code == 302 and saved['photo_filename'].endswith('.png') and 'listing-photo' in detail, 'z48. valid photo upload is stored and shown on listing detail')
    image_response = client.get('/uploads/' + saved['photo_filename'])
    check(image_response.status_code == 200 and image_response.data == png_bytes, 'z49. signed-in user can load the uploaded photo')
    check(app.test_client().get('/uploads/' + saved['photo_filename']).status_code == 302, 'z50. uploaded photos require sign-in')
    before = len(owned)
    bad = base_photo_listing_form('Fake image')
    bad['photo'] = (io.BytesIO(b'<script>alert(1)</script>'), 'evil.png')
    token = get_csrf_token(client, '/listings/new')
    client.post('/listings/create', data=dict(bad, csrf_token=token), content_type='multipart/form-data')
    check('Photo must be a JPG, PNG, GIF or WebP image.' in body_of(client, '/listings/new') and len(get_listings_by_owner(1)) == before, 'z51. non-image file with image extension is rejected')
    big = base_photo_listing_form('Big image')
    big['photo'] = (io.BytesIO(b'\x89PNG\r\n\x1a\n' + b'\x00' * MAX_PHOTO_BYTES), 'big.png')
    token = get_csrf_token(client, '/listings/new')
    client.post('/listings/create', data=dict(big, csrf_token=token), content_type='multipart/form-data')
    check('Photo must be 2 MB or smaller.' in body_of(client, '/listings/new') and len(get_listings_by_owner(1)) == before, 'z52. oversized photo is rejected')
    no_photo = base_photo_listing_form('No photo item')
    token = get_csrf_token(client, '/listings/new')
    client.post('/listings/create', data=dict(no_photo, csrf_token=token))
    newest = None
    for item in get_listings_by_owner(1):
        if item['title'] == 'No photo item':
            newest = item
    check(newest['photo_filename'] == '' and 'listing-photo' not in body_of(client, '/listings/' + str(newest['id'])), 'z53. listing without a photo still works with icon fallback')


def check_stylesheets_load():
    run_seed()
    client = sign_in_new_client(1)
    for path in ['/', '/login', '/signup', '/discover', '/listings/1', '/listings/new', '/my-listings', '/my-records', '/listings/999999']:
        links = re.findall(r'<link rel="stylesheet" href="([^"]+)"', body_of(client, path))
        check(len(links) >= 1, 'z24. page ' + path + ' links a stylesheet')
        for link in links:
            check(client.get(link).status_code == 200, 'z24. stylesheet ' + link + ' loads')


if __name__ == '__main__':
    main()
