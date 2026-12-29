"""Page Object: all locators and actions for the TaskFlow screen live here."""
from playwright.sync_api import Page, expect


class TaskFlowPage:
    def __init__(self, page: Page, url: str):
        self.page = page
        self.url = url
        self.username = page.get_by_label("Username")
        self.password = page.get_by_label("Password")
        self.login_button = page.get_by_role("button", name="Log in")
        self.logout_button = page.get_by_role("button", name="Log out")
        self.new_task = page.get_by_label("New task")
        self.priority = page.get_by_label("Priority")
        self.add_button = page.get_by_role("button", name="Add task")
        self.tasks = page.get_by_role("listitem")
        self.counter = page.get_by_test_id("counter")
        self.message = page.get_by_role("alert")

    def open(self):
        self.page.goto(self.url)

    def login(self, username, password):
        self.username.fill(username)
        self.password.fill(password)
        self.login_button.click()

    def add_task(self, title, priority="medium"):
        self.new_task.fill(title)
        self.priority.select_option(priority)
        self.add_button.click()
        # The app clears the box after saving. Wait, so the next step is not typed too early.
        expect(self.new_task).to_have_value("")

    def task(self, title):
        return self.tasks.filter(has_text=title)

    def mark_done(self, title):
        self.page.get_by_label(f"Done: {title}").check()

    def delete(self, title):
        self.task(title).get_by_role("button", name="Delete").click()
