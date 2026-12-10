# app/seed/colleges.py
# Inserts the fixed demo colleges used by the seed run.
# Called by: app/seed/run_seed.py


def add_colleges(connection):
    colleges = [
        ('College A', 'Area 1', 'City 1'),
        ('College B', 'Area 2', 'City 1'),
        ('College C', 'Area 3', 'City 1'),
    ]
    for name, area, city in colleges:
        connection.execute(
            'INSERT INTO colleges (name, area, city) VALUES (?, ?, ?)',
            (name, area, city),
        )
