# TaskFlow QA Automation

A small task manager web app (Flask) with a REST API, tested with PyTest and Playwright in a GitHub Actions pipeline.

## What is covered
- **UI tests:** login, add, complete and delete tasks, error messages, logout (Page Object Model)
- **API tests:** health, login, authorization, create, update, delete, input validation
- **Suites:** `smoke` (5 critical checks) and regression (all 19 tests)
- **CI/CD:** smoke runs first, regression runs only if smoke passes, reports are uploaded

## Setup
You need Python 3.10 or newer, Git and Visual Studio Code.

Windows (PowerShell):

    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    playwright install chromium

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.

macOS or Linux: use `python3 -m venv .venv` and `source .venv/bin/activate`.

## Run the app in your browser

    python app.py

Open http://127.0.0.1:5000. Demo login: `tester` / `demo-pass-123`. Press Ctrl+C to stop.

## Run the tests
The tests start the app themselves.

| Goal | Command |
|---|---|
| Regression (all tests) | `pytest -v` |
| Smoke only | `pytest -m smoke -v` |
| Watch the browser | `pytest tests/ui --headed --slowmo 500` |
| API tests only | `pytest tests/api -v` |

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Is the app running? |
| POST | `/api/login` | Get a token |
| GET | `/api/tasks` | List tasks (token needed) |
| POST | `/api/tasks` | Add a task (token needed) |
| PATCH | `/api/tasks/{id}` | Mark done or not done (token needed) |
| DELETE | `/api/tasks/{id}` | Delete a task (token needed) |

## Project layout

    app.py                     web app and API
    templates/, static/        the screen
    pages/taskflow_page.py     Page Object (locators and actions)
    tests/conftest.py          shared setup
    tests/ui/test_ui.py        browser tests
    tests/api/test_api.py      API tests
    pytest.ini                 PyTest settings and markers
    .github/workflows/qa.yml   pipeline

This is a practice project. The login is a demo value and data resets when the app restarts.
