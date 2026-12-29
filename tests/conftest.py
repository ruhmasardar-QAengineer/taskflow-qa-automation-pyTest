"""Shared fixtures. Every test gets its own fresh app, so tests never affect each other."""
import threading

import pytest
from werkzeug.serving import make_server

from app import DEMO_PASSWORD, DEMO_USER, create_app
from pages.taskflow_page import TaskFlowPage


@pytest.fixture
def server():
    """Start the app on a free port, give the test its address, then stop it."""
    httpd = make_server("127.0.0.1", 0, create_app(), threaded=True)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{httpd.server_port}"
    httpd.shutdown()
    thread.join()


@pytest.fixture
def credentials():
    return {"username": DEMO_USER, "password": DEMO_PASSWORD}


@pytest.fixture
def api(playwright, server):
    """API client that is not logged in."""
    client = playwright.request.new_context(base_url=server)
    yield client
    client.dispose()


@pytest.fixture
def auth_api(playwright, server, api, credentials):
    """API client that is already logged in."""
    token = api.post("/api/login", data=credentials).json()["token"]
    client = playwright.request.new_context(
        base_url=server, extra_http_headers={"Authorization": f"Bearer {token}"}
    )
    yield client
    client.dispose()


@pytest.fixture
def app_page(page, server):
    """The login screen, opened in a browser."""
    taskflow = TaskFlowPage(page, server)
    taskflow.open()
    return taskflow


@pytest.fixture
def board(app_page, credentials):
    """The task board, already logged in."""
    app_page.login(**credentials)
    return app_page
