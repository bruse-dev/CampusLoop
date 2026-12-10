# app/transactions/cards.py
# Builds HTML for transaction record boxes on My records page.
# Called by: app/transactions/routes.py

from html import escape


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
        html = html + '<h3 class="recordheading">' + escape(record['listing_title']) + '</h3>'
        html = html + '<p>Type: ' + escape(record['type']) + ' · Price: ₹' + str(record['agreed_price']) + ' · Status: ' + escape(record['status']) + '</p> '
        html = html + '<p>Owner: ' + escape(record['owner_name']) + ' (' + escape(record['owner_email']) + ') · Recipient: ' + escape(record['recipient_name']) + ' (' + escape(record['recipient_email']) + ')</p>'
        html = html + rent_line
        html = html + '<p>Owner confirmed: ' + owner_confirmed + ' · Recipient confirmed: ' + recipient_confirmed + '</p>'
        html = html + '</div>'
    return html
