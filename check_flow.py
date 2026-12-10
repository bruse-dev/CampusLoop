# check_flow.py
# Runs the whole buy and rent flow with Flask test clients.
# Run with: python check_flow.py

import sys

from app import app
from app.seed.run_seed import run_seed


def check(condition, message):
    if condition is False:
        print('FAIL: ' + message)
        sys.exit(1)
    print('PASS: ' + message)


run_seed()
recipient = app.test_client()
owner = app.test_client()

check(recipient.post('/login', data={'email': 'aarav@collegea.example', 'password': 'campus123'}).status_code == 302, 'a. login works')

wrong_client = app.test_client()
wrong_login = wrong_client.post('/login', data={'email': 'aarav@collegea.example', 'password': 'wrong'})
check(wrong_login.status_code == 302 and 'Wrong email or password.' in wrong_client.get('/login').get_data(as_text=True), 'a2. wrong password shows message')

check(app.test_client().get('/discover').status_code == 302, 'a3. discover redirects when not logged in')

dup_client = app.test_client()
dup_signup = dup_client.post('/signup', data={'name': 'Test', 'email': 'aarav@collegea.example', 'password': 'longpassword1'})
check(dup_signup.status_code == 302 and 'This email is already registered.' in dup_client.get('/signup').get_data(as_text=True), 'a4. duplicate email shows message')

short_client = app.test_client()
short_client.post('/signup', data={'name': 'Test', 'email': 'new@collegea.example', 'password': 'short'})
check('Password must be at least 8 characters.' in short_client.get('/signup').get_data(as_text=True), 'a5. short password shows message')

new_client = app.test_client()
new_signup = new_client.post('/signup', data={'name': 'Test', 'email': 'new@collegea.example', 'password': 'longpassword1'})
new_login = new_client.post('/login', data={'email': 'new@collegea.example', 'password': 'longpassword1'})
check(new_signup.status_code == 302 and new_login.status_code == 302 and new_client.get('/discover').status_code == 200, 'a6. signup then login works')

check('Scientific calculator' in recipient.get('/discover').get_data(as_text=True), 'b. discover shows listing')

search_text = recipient.get('/discover?search=calculator').get_data(as_text=True)
check('Scientific calculator' in search_text and 'LAN cable' not in search_text, 'c. search filters listings')

bad_rent = recipient.post('/listings/2/interested', data={'type': 'rent'})
check(bad_rent.status_code == 302 and 'Rent start and end date and time are required.' in recipient.get('/listings/2').get_data(as_text=True), 'd. missing rent dates shows message')

check(recipient.post('/listings/2/interested', data={'type': 'rent', 'rent_start': '2026-12-12T10:00', 'rent_end': '2026-12-14T10:00'}).status_code == 302, 'e. rent interest works')

buy = recipient.post('/listings/1/interested', data={'type': 'buy'})
check(buy.status_code == 302 and 'interested' in recipient.get('/my-records').get_data(as_text=True), 'f. buy interest works')

owner.post('/login', data={'email': 'diya@collegea.example', 'password': 'campus123'})
owner.post('/records/1/handed-over')
check('Only the owner can mark an item as handed over.' in owner.get('/my-records').get_data(as_text=True), 'g. wrong owner blocked')

owner.post('/records/2/handed-over')
owner.post('/records/2/confirm')
check('handed_over' in owner.get('/my-records').get_data(as_text=True), 'h. owner handed over and confirmed')

recipient.post('/records/2/confirm')
check('completed' in recipient.get('/my-records').get_data(as_text=True), 'i. recipient confirms and record completes')

check('completed' in recipient.get('/listings/1').get_data(as_text=True), 'j. listing shows completed')

print('ALL CHECKS PASSED')
