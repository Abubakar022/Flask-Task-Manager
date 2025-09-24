import json
import pytest
from app import create_app
from models import db, Task

@pytest.fixture
def app():
    # Use a test config with in-memory SQLite
    class TestConfig:
        TESTING = True
        SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
        SQLALCHEMY_TRACK_MODIFICATIONS = False
        SECRET_KEY = 'test'

    app = create_app(TestConfig)

    # Create tables
    with app.app_context():
        db.create_all()
        yield app
    # teardown handled by fixture scope

@pytest.fixture
def client(app):
    return app.test_client()

def test_create_and_list_tasks(client):
    # create
    resp = client.post('/api/tasks', json={'title': 'Test task'})
    assert resp.status_code == 201
    data = resp.get_json()
    assert data['title'] == 'Test task'
    assert data['completed'] is False

    # list
    resp = client.get('/api/tasks')
    assert resp.status_code == 200
    items = resp.get_json()
    assert isinstance(items, list)
    assert items[0]['title'] == 'Test task'

def test_mark_complete_and_delete(client):
    # create
    resp = client.post('/api/tasks', json={'title': 'Another'})
    t = resp.get_json()
    tid = t['id']

    # mark complete
    resp = client.put(f'/api/tasks/{tid}', json={'completed': True})
    assert resp.status_code == 200
    t2 = resp.get_json()
    assert t2['completed'] is True

    # delete
    resp = client.delete(f'/api/tasks/{tid}')
    assert resp.status_code == 204

    # list and check
    resp = client.get('/api/tasks')
    items = resp.get_json()
    assert all(item['id'] != tid for item in items)