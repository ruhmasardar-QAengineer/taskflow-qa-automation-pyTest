import pytest
from playwright.sync_api import expect


@pytest.mark.smoke
def test_user_can_log_in(board):
    expect(board.counter).to_have_text("0 open of 0")
    expect(board.logout_button).to_be_visible()


def test_wrong_password_shows_error(app_page, credentials):
    app_page.login(credentials["username"], "wrong")
    expect(app_page.message).to_have_text("Invalid username or password")
    expect(app_page.logout_button).to_be_hidden()


@pytest.mark.smoke
def test_user_can_add_task(board):
    board.add_task("Write test plan", "high")
    expect(board.task("Write test plan")).to_contain_text("high")
    expect(board.counter).to_have_text("1 open of 1")


def test_empty_title_shows_error(board):
    board.add_task("")
    expect(board.message).to_have_text("Title is required")
    expect(board.tasks).to_have_count(0)


def test_user_can_complete_task(board):
    board.add_task("Run regression")
    board.mark_done("Run regression")
    expect(board.counter).to_have_text("0 open of 1")


def test_user_can_delete_task(board):
    board.add_task("Old task")
    board.add_task("Keep me")
    board.delete("Old task")
    expect(board.tasks).to_have_count(1)
    expect(board.task("Keep me")).to_be_visible()


def test_user_can_log_out(board):
    board.logout_button.click()
    expect(board.login_button).to_be_visible()
