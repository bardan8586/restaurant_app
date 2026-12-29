"""Flow tests for booking and admin on a fresh demo database."""

from datetime import date, timedelta

from app import create_app
from models import Table, db


def _tomorrow():
    return (date.today() + timedelta(days=1)).isoformat()


def test_startup_seeds_tables_and_admin_can_log_in():
    app = create_app('testing')
    client = app.test_client()

    stats = client.get('/api/stats')
    assert stats.status_code == 200
    assert stats.get_json()['total_tables'] > 0

    login = client.post('/login', data={'username': 'admin', 'password': 'admin123'})
    assert login.status_code == 302
    dashboard = client.get('/admin')
    assert dashboard.status_code == 200
    tables = client.get('/admin/tables')
    assert tables.status_code == 200
    reservations = client.get('/admin/reservations')
    assert reservations.status_code == 200


def test_booking_without_email_and_admin_confirm_cancel():
    app = create_app('testing')
    client = app.test_client()
    booking_date = _tomorrow()

    available = client.get(
        '/api/tables/available',
        query_string={'date': booking_date, 'time': '19:00', 'party_size': 2},
    )
    assert available.status_code == 200
    assert available.get_json()['count'] > 0

    first = client.post('/api/reservations', json={
        'first_name': 'Ada',
        'last_name': 'Lovelace',
        'phone': '+61 400111222',
        'email': '',
        'date': booking_date,
        'time': '19:00',
        'party_size': 2,
    })
    assert first.status_code == 201
    reservation_id = first.get_json()['reservation']['reservation_id']

    second = client.post('/api/reservations', json={
        'first_name': 'Alan',
        'last_name': 'Turing',
        'phone': '+61 400333444',
        'email': '',
        'date': booking_date,
        'time': '19:30',
        'party_size': 2,
    })
    assert second.status_code == 201

    client.post('/login', data={'username': 'admin', 'password': 'admin123'})
    confirm = client.post(f'/api/reservations/{reservation_id}/confirm')
    assert confirm.status_code == 200
    cancel = client.post(f'/api/reservations/{reservation_id}/cancel')
    assert cancel.status_code == 200

    rebook = client.post('/api/reservations', json={
        'first_name': 'Grace',
        'last_name': 'Hopper',
        'phone': '+61 400555666',
        'date': booking_date,
        'time': '19:00',
        'party_size': 2,
    })
    assert rebook.status_code == 201


def test_admin_can_add_table():
    app = create_app('testing')
    client = app.test_client()
    client.post('/login', data={'username': 'admin', 'password': 'admin123'})

    created = client.post('/api/tables', json={
        'table_number': 20,
        'capacity': 4,
        'location': 'Patio',
        'status': 'available',
    })
    assert created.status_code == 201

    with app.app_context():
        assert Table.query.filter_by(table_number=20).first() is not None
        db.session.remove()
