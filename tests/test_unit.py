"""
Unit Tests — TaskFlow
Testing core task logic in isolation.
Author: Andronikos Papanastasiou
"""
import pytest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))
from app import app, tasks


@pytest.fixture(autouse=True)
def clear_tasks():
    """Reset task store before every test."""
    tasks.clear()
    yield
    tasks.clear()


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as c:
        yield c


# ── CREATE ──────────────────────────────────────────────

class TestCreateTask:

    def test_create_task_returns_201(self, client):
        r = client.post('/api/tasks', json={"title": "Write unit tests"})
        assert r.status_code == 201

    def test_create_task_returns_correct_fields(self, client):
        r = client.post('/api/tasks', json={"title": "Buy groceries", "priority": "high"})
        data = r.get_json()
        assert data['title'] == "Buy groceries"
        assert data['priority'] == "high"
        assert data['done'] is False
        assert 'id' in data
        assert 'created_at' in data

    def test_create_task_default_priority_is_medium(self, client):
        r = client.post('/api/tasks', json={"title": "Default priority task"})
        assert r.get_json()['priority'] == 'medium'

    def test_create_task_strips_whitespace(self, client):
        r = client.post('/api/tasks', json={"title": "   Trim me   "})
        assert r.get_json()['title'] == "Trim me"

    def test_create_task_empty_title_returns_400(self, client):
        r = client.post('/api/tasks', json={"title": ""})
        assert r.status_code == 400

    def test_create_task_whitespace_only_title_returns_400(self, client):
        r = client.post('/api/tasks', json={"title": "    "})
        assert r.status_code == 400

    def test_create_task_no_body_returns_400(self, client):
        r = client.post('/api/tasks', json={})
        assert r.status_code == 400

    def test_create_task_invalid_priority_returns_400(self, client):
        r = client.post('/api/tasks', json={"title": "Test", "priority": "extreme"})
        assert r.status_code == 400

    def test_create_task_title_too_long_returns_400(self, client):
        r = client.post('/api/tasks', json={"title": "x" * 121})
        assert r.status_code == 400

    def test_create_task_title_max_length_allowed(self, client):
        r = client.post('/api/tasks', json={"title": "x" * 120})
        assert r.status_code == 201

    def test_create_multiple_tasks_have_unique_ids(self, client):
        r1 = client.post('/api/tasks', json={"title": "Task one"})
        r2 = client.post('/api/tasks', json={"title": "Task two"})
        assert r1.get_json()['id'] != r2.get_json()['id']


# ── READ ─────────────────────────────────────────────────

class TestGetTasks:

    def test_get_tasks_empty_returns_200(self, client):
        r = client.get('/api/tasks')
        assert r.status_code == 200

    def test_get_tasks_empty_returns_empty_list(self, client):
        data = client.get('/api/tasks').get_json()
        assert data['tasks'] == []
        assert data['count'] == 0

    def test_get_tasks_returns_all_created(self, client):
        client.post('/api/tasks', json={"title": "Alpha"})
        client.post('/api/tasks', json={"title": "Beta"})
        data = client.get('/api/tasks').get_json()
        assert data['count'] == 2
        titles = [t['title'] for t in data['tasks']]
        assert 'Alpha' in titles
        assert 'Beta' in titles

    def test_get_single_task_returns_200(self, client):
        task_id = client.post('/api/tasks', json={"title": "Single"}).get_json()['id']
        r = client.get(f'/api/tasks/{task_id}')
        assert r.status_code == 200

    def test_get_nonexistent_task_returns_404(self, client):
        r = client.get('/api/tasks/nonexistent-id')
        assert r.status_code == 404


# ── TOGGLE ───────────────────────────────────────────────

class TestToggleTask:

    def test_toggle_marks_task_done(self, client):
        task_id = client.post('/api/tasks', json={"title": "Toggle me"}).get_json()['id']
        r = client.patch(f'/api/tasks/{task_id}/toggle')
        assert r.get_json()['done'] is True

    def test_toggle_twice_returns_to_undone(self, client):
        task_id = client.post('/api/tasks', json={"title": "Toggle twice"}).get_json()['id']
        client.patch(f'/api/tasks/{task_id}/toggle')
        r = client.patch(f'/api/tasks/{task_id}/toggle')
        assert r.get_json()['done'] is False

    def test_toggle_nonexistent_task_returns_404(self, client):
        r = client.patch('/api/tasks/fake-id/toggle')
        assert r.status_code == 404

    def test_toggle_does_not_change_title(self, client):
        task_id = client.post('/api/tasks', json={"title": "Keep my title"}).get_json()['id']
        r = client.patch(f'/api/tasks/{task_id}/toggle')
        assert r.get_json()['title'] == "Keep my title"


# ── DELETE ───────────────────────────────────────────────

class TestDeleteTask:

    def test_delete_task_returns_200(self, client):
        task_id = client.post('/api/tasks', json={"title": "Delete me"}).get_json()['id']
        r = client.delete(f'/api/tasks/{task_id}')
        assert r.status_code == 200

    def test_deleted_task_no_longer_in_list(self, client):
        task_id = client.post('/api/tasks', json={"title": "Gone"}).get_json()['id']
        client.delete(f'/api/tasks/{task_id}')
        data = client.get('/api/tasks').get_json()
        ids = [t['id'] for t in data['tasks']]
        assert task_id not in ids

    def test_delete_nonexistent_task_returns_404(self, client):
        r = client.delete('/api/tasks/does-not-exist')
        assert r.status_code == 404

    def test_delete_reduces_task_count(self, client):
        t1 = client.post('/api/tasks', json={"title": "One"}).get_json()['id']
        client.post('/api/tasks', json={"title": "Two"})
        client.delete(f'/api/tasks/{t1}')
        data = client.get('/api/tasks').get_json()
        assert data['count'] == 1
