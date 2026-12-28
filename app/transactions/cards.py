# app/transactions/cards.py
# Builds HTML for transaction record boxes on My records page.
# Called by: app/transactions/routes.py

from html import escape

from app.web.render import build_csrf_input


def format_record_type(text):
    if text == 'buy':
        return 'Buy'
    if text == 'rent':
        return 'Rent'
    return escape(text)


def format_record_status(text):
    if text == 'interested':
        return 'Interested'
    if text == 'handed_over':
        return 'Handed over'
    if text == 'completed':
        return 'Completed'
    if text == 'cancelled':
        return 'Cancelled'
    return escape(text)


def build_action_buttons(record, viewer_id):
    record_id = str(record['id'])
    csrf_input = build_csrf_input()
    if record['status'] == 'interested':
        cancel_form = '<form method="post" action="/records/' + record_id + '/cancel" class="inline-form">' + csrf_input + '<button class="button" type="submit">Cancel request</button></form>'
        if viewer_id == record['owner_id']:
            return '<form method="post" action="/records/' + record_id + '/handed-over" class="inline-form">' + csrf_input + '<button class="button" type="submit">Mark as handed over</button> </form>' + cancel_form
        if viewer_id == record['recipient_id']:
            return '<p class="empty-message">Waiting for the owner to hand over.</p>' + cancel_form
    if record['status'] == 'handed_over':
        already_confirmed = False
        if viewer_id == record['owner_id'] and record['owner_confirmed_at'] != '':
            already_confirmed = True
        if viewer_id == record['recipient_id'] and record['recipient_confirmed_at'] != '':
            already_confirmed = True
        if already_confirmed:
            return '<p class="empty-message">Waiting for the other side to confirm.</p>'
        return '<form method="post" action="/records/' + record_id + '/confirm" class="inline-form">' + csrf_input + '<button class="button" type="submit">Confirm completion</button></form>'
    if record['status'] == 'completed':
        return '<p class="empty-message">Completed.</p>'
    return ''


def build_record_boxes(records, viewer_id):
    html = ''
    for record in records:
        rent_line = ''
        if record['type'] == 'rent':
            start_text = record['rent_start'].replace('T', ' ')
            end_text = record['rent_end'].replace('T', ' ')
            rent_line = '<p>Rent: ' + escape(start_text) + ' to ' + escape(end_text)
            rent_line = rent_line + ' · Deposit (information only): ₹' + str(record['deposit_amount_recorded']) + '</p>'
        owner_confirmed = 'no'
        if record['owner_confirmed_at'] != '':
            owner_confirmed = 'yes'
        recipient_confirmed = 'no'
        if record['recipient_confirmed_at'] != '':
            recipient_confirmed = 'yes'
        html = html + '<div class="record-box">'
        html = html + '<h3 class="record-heading">' + escape(record['listing_title']) + '</h3>'
        html = html + '<p>Type: ' + format_record_type(record['type']) + ' · Quantity: ' + escape(str(record['quantity'])) + ' · Price: ₹' + str(record['agreed_price']) + ' · Status: ' + format_record_status(record['status']) + '</p> '
        html = html + '<p>Owner: ' + escape(record['owner_name']) + ' (' + escape(record['owner_email']) + ') · Recipient: ' + escape(record['recipient_name']) + ' (' + escape(record['recipient_email']) + ')</p>'
        html = html + rent_line
        if record['message'] != '':
            html = html + '<p>Message: ' + escape(record['message']) + '</p>'
        html = html + '<p>Owner confirmed: ' + owner_confirmed + ' · Recipient confirmed: ' + recipient_confirmed + '</p>'
        html = html + build_action_buttons(record, viewer_id)
        html = html + '</div>'
    return html
