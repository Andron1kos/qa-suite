# TaskFlow — QA Test Suite

A full QA test suite written on top of a simple task manager web app.  
Built as a portfolio project by **Andronikos Papanastasiou**.

---

## Test Results

| Metric | Result |
|---|---|
| Total tests | **36** |
| Passing | **36 ✅** |
| Failing | **0** |
| Coverage | **96%** |
| Test types | Unit · Integration |

---

## Project Structure

```
qa-suite/
├── app/
│   └── app.py              # Flask task manager app (the system under test)
├── tests/
│   ├── conftest.py         # Shared fixtures
│   ├── test_unit.py        # Unit tests (28 tests)
│   └── test_integration.py # Integration tests (12 tests)
├── .github/
│   └── workflows/
│       └── ci.yml          # GitHub Actions CI pipeline
├── requirements.txt
└── README.md
```

---

## What Is Tested

### Unit Tests (`test_unit.py`) — 28 tests

**TestCreateTask (11 tests)**
- Returns 201 on valid creation
- Returns correct fields (title, priority, done, id, created_at)
- Default priority is `medium`
- Strips leading/trailing whitespace from title
- Returns 400 on empty title
- Returns 400 on whitespace-only title
- Returns 400 on missing body
- Returns 400 on invalid priority value
- Returns 400 when title exceeds 120 chars
- Allows title of exactly 120 chars
- Multiple tasks always have unique IDs

**TestGetTasks (5 tests)**
- Returns 200 on empty task list
- Returns empty list and count=0 when no tasks
- Returns all created tasks
- Returns single task by ID
- Returns 404 for non-existent task ID

**TestToggleTask (4 tests)**
- Toggle marks task as done
- Toggle twice returns task to not-done
- Toggle on non-existent task returns 404
- Toggle does not mutate task title

**TestDeleteTask (4 tests)**
- Delete returns 200
- Deleted task absent from task list
- Delete non-existent task returns 404
- Delete reduces task count by 1

---

### Integration Tests (`test_integration.py`) — 12 tests

**TestTaskLifecycle (8 tests)**
- Create → Read: fields consistent
- Create → Toggle → List: done state reflects correctly
- Create → Delete → Get: 404 confirmed
- Bulk create 10 tasks: count matches exactly
- Create 5, delete 2: count is 3
- Toggle all tasks: all marked done
- Priority unchanged after toggle
- Task list order stable (insertion order)

**TestEdgeCases (4 tests)**
- Special characters (`<script>`, `&`) handled safely
- Unicode titles (Greek + French) stored correctly
- 4 consecutive toggles = not-done (even count)
- Completed task can still be deleted

---

## Test Plan

**Scope:** REST API layer of the TaskFlow task manager.

**In scope:**
- All CRUD endpoints (`GET`, `POST`, `PATCH`, `DELETE`)
- Input validation (empty, whitespace, length, invalid values)
- State management (toggle idempotency, count consistency)
- Edge cases (unicode, special chars, repeated operations)

**Out of scope (for this suite):**
- UI/browser tests (Selenium)
- Performance / load testing
- Authentication flows

**Risk areas identified:**
- Title sanitisation (XSS-like input) → covered ✅
- Toggle idempotency (even/odd parity) → covered ✅
- Count consistency after bulk ops → covered ✅

---

## How to Run

```bash
# Install dependencies
pip install -r requirements.txt

# Run all tests
pytest tests/ -v

# Run with coverage report
pytest tests/ -v --cov=app --cov-report=term-missing

# Run only unit tests
pytest tests/test_unit.py -v

# Run only integration tests
pytest tests/test_integration.py -v
```

---

## CI Pipeline

Tests run automatically on every push and pull request via GitHub Actions.  
See `.github/workflows/ci.yml`.

---

## Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.12 | Language |
| Flask 3.0 | Web framework (system under test) |
| pytest 8.2 | Test runner |
| pytest-cov | Coverage reporting |
| GitHub Actions | CI/CD pipeline |

---

## Author

**Andronikos Papanastasiou**  
Junior Software Engineer · Kavala, Greece  
[contra.com/andronikos](https://contra.com) · [papanastasiouandr@gmail.com](mailto:papanastasiouandr@gmail.com)
