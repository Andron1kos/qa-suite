"""
Integration Tests — TaskFlow
Testing multi-step API flows and data consistency.
Author: Andronikos Papanastasiou
"""
import pytest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))
from app import app, tasks


@pytest.fixture(autouse=True)
def clear_tasks():
    tasks.clear()
    yield
    tasks.clear()


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as c:
        yield c


# ── FULL LIFECYCLE FLOWS ─────────────────────────────────

class TestTaskLifecycle:

    def test_create_then_read_flow(self, client):
        """Create a task → fetch it by ID → verify fields match."""
        payload = {"title": "Integration test task", "priority": "high"}
        created = client.post('/api/tasks', json=payload).get_json()
        fetched = client.get(f'/api/tasks/{created["id"]}').get_json()
        assert fetched['title'] == created['title']
        assert fetched['priority'] == created['priority']
        assert fetched['done'] == created['done']

    def test_create_toggle_verify_flow(self, client):
        """Create → toggle → verify done state in task list."""
        task_id = client.post('/api/tasks', json={"title": "Flow task"}).get_json()['id']
        client.patch(f'/api/tasks/{task_id}/toggle')
        tasks_list = client.get('/api/tasks').get_json()['tasks']
        task = next(t for t in tasks_list if t['id'] == task_id)
        assert task['done'] is True

    def test_create_delete_verify_gone(self, client):
        """Create → delete → confirm task absent from list."""
        task_id = client.post('/api/tasks', json={"title": "Will be deleted"}).get_json()['id']
        client.delete(f'/api/tasks/{task_id}')
        r = client.get(f'/api/tasks/{task_id}')
        assert r.status_code == 404

    def test_bulk_create_count_matches(self, client):
        """Create 10 tasks → verify count is exactly 10."""
        for i in range(10):
            client.post('/api/tasks', json={"title": f"Task {i}"})
        data = client.get('/api/tasks').get_json()
        assert data['count'] == 10

    def test_partial_delete_count_consistent(self, client):
        """Create 5, delete 2 → count should be 3."""
        ids = []
        for i in range(5):
            ids.append(client.post('/api/tasks', json={"title": f"T{i}"}).get_json()['id'])
        client.delete(f'/api/tasks/{ids[0]}')
        client.delete(f'/api/tasks/{ids[1]}')
        data = client.get('/api/tasks').get_json()
        assert data['count'] == 3

    def test_toggle_all_tasks_all_done(self, client):
        """Create 3, toggle all → all should be done."""
        ids = [client.post('/api/tasks', json={"title": f"T{i}"}).get_json()['id'] for i in range(3)]
        for tid in ids:
            client.patch(f'/api/tasks/{tid}/toggle')
        task_list = client.get('/api/tasks').get_json()['tasks']
        assert all(t['done'] for t in task_list)

    def test_priority_preserved_through_toggle(self, client):
        """Priority must not change when task is toggled."""
        task_id = client.post('/api/tasks', json={"title": "Prio test", "priority": "high"}).get_json()['id']
        r = client.patch(f'/api/tasks/{task_id}/toggle')
        assert r.get_json()['priority'] == 'high'

    def test_task_list_order_stable(self, client):
        """Tasks returned in consistent order (insertion order)."""
        titles = ["Alpha", "Beta", "Gamma"]
        for t in titles:
            client.post('/api/tasks', json={"title": t})
        returned = [t['title'] for t in client.get('/api/tasks').get_json()['tasks']]
        assert returned == titles


# ── EDGE CASES ────────────────────────────────────────────

class TestEdgeCases:

    def test_special_characters_in_title(self, client):
        """Title with special chars should be stored and returned as-is."""
        title = "Fix <script>alert('xss')</script> bug"
        r = client.post('/api/tasks', json={"title": title})
        assert r.status_code == 201
        assert r.get_json()['title'] == title

    def test_unicode_title(self, client):
        """Greek and French unicode characters should be handled correctly."""
        title = "Ελληνική εργασία — tâche française"
        r = client.post('/api/tasks', json={"title": title})
        assert r.status_code == 201
        assert r.get_json()['title'] == title

    def test_concurrent_toggles_consistent(self, client):
        """Toggling same task 4 times should end up as not-done."""
        task_id = client.post('/api/tasks', json={"title": "Multi toggle"}).get_json()['id']
        for _ in range(4):
            client.patch(f'/api/tasks/{task_id}/toggle')
        r = client.get(f'/api/tasks/{task_id}')
        assert r.get_json()['done'] is False

    def test_delete_already_done_task(self, client):
        """Should be able to delete a completed task."""
        task_id = client.post('/api/tasks', json={"title": "Done task"}).get_json()['id']
        client.patch(f'/api/tasks/{task_id}/toggle')
        r = client.delete(f'/api/tasks/{task_id}')
        assert r.status_code == 200
