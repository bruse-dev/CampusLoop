# app/seed/listings.py
# Inserts the six fixed demo listings owned by the seeded users.
# Called by: app/seed/run_seed.py


def add_listings(connection):
    rows = [
        ('Scientific calculator', 2, 'Electronics', 'sell', 450, 0, 0, 'Good',
         'Library gate', 1, '', ''),
        ('LAN cable', 3, 'Electronics', 'rent', 0, 10, 50, 'Good',
         'Hostel A lobby', 0, '2026-12-10T09:00', '2027-01-31T18:00'),
        ('Lab coat', 4, 'Lab', 'rent', 0, 15, 100, 'Like new',
         'Lab block entrance', 1, '2026-12-10T09:00', '2027-01-31T18:00'),
        ('Mini drafter', 5, 'Drawing', 'sell', 300, 0, 0, 'Fair',
         'Canteen', 0, '', ''),
        ('Event prop set', 2, 'Events', 'rent', 0, 80, 300, 'Good',
         'Auditorium foyer', 1, '2026-12-10T09:00', '2027-02-28T18:00'),
        ('Bedsheet', 3, 'Room', 'sell', 200, 0, 0, 'Good',
         'Hostel A lobby', 1, '', ''),
    ]
    created_at_values = [
        '2026-12-01T10:00:00',
        '2026-12-02T10:00:00',
        '2026-12-03T10:00:00',
        '2026-12-04T10:00:00',
        '2026-12-05T10:00:00',
        '2026-12-06T10:00:00',
    ]
    index = 0
    for row in rows:
        title, owner_id, category, mode = row[0], row[1], row[2], row[3]
        price, rent_per_hour, deposit, condition = row[4], row[5], row[6], row[7]
        pickup_area, negotiable = row[8], row[9]
        available_from, available_to = row[10], row[11]
        connection.execute(
            'INSERT INTO listings (title, owner_id, category, mode, price, '
            'rent_per_hour, deposit_amount_recorded, condition, pickup_area, '
            'negotiable, available_from, available_to, description, status, '
            'created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
            (title, owner_id, category, mode, price, rent_per_hour, deposit,
             condition, pickup_area, negotiable, available_from, available_to,
             'Clean and ready for pickup.', 'available',
             created_at_values[index]),
        )
        index += 1
