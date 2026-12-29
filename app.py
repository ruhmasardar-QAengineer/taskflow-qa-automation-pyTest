"""TaskFlow: a small demo web app with a REST API, built for test automation."""
import secrets
from functools import wraps

from flask import Flask, jsonify, render_template, request

# Demo-only login for this practice app. Never reuse a real password here.
DEMO_USER = "tester"
DEMO_PASSWORD = "demo-pass-123"
PRIORITIES = ("low", "medium", "high")


def create_app():
    app = Flask(__name__)
    tasks = {}          # data lives in memory and resets when the app restarts
    tokens = set()
    next_id = [1]

    def error(message, status):
        return jsonify(error=message), status

    def login_required(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            token = request.headers.get("Authorization", "").removeprefix("Bearer ")
            if token not in tokens:
                return error("Login required", 401)
            return view(*args, **kwargs)
        return wrapper

    def body():
        data = request.get_json(silent=True)
        return data if isinstance(data, dict) else {}

    @app.get("/")
    def home():
        return render_template("index.html")

    @app.get("/api/health")
    def health():
        return jsonify(status="ok")

    @app.post("/api/login")
    def login():
        data = body()
        if data.get("username") != DEMO_USER or data.get("password") != DEMO_PASSWORD:
            return error("Invalid username or password", 401)
        token = secrets.token_hex(16)
        tokens.add(token)
        return jsonify(token=token)

    @app.get("/api/tasks")
    @login_required
    def list_tasks():
        return jsonify(list(tasks.values()))

    @app.post("/api/tasks")
    @login_required
    def add_task():
        data = body()
        title = data.get("title")
        priority = data.get("priority", "medium")
        if not isinstance(title, str) or not title.strip():
            return error("Title is required", 400)
        if len(title.strip()) > 60:
            return error("Title must be 60 characters or fewer", 400)
        if priority not in PRIORITIES:
            return error("Priority must be low, medium or high", 400)
        task = {"id": next_id[0], "title": title.strip(), "priority": priority, "done": False}
        tasks[task["id"]] = task
        next_id[0] += 1
        return jsonify(task), 201

    @app.patch("/api/tasks/<int:task_id>")
    @login_required
    def update_task(task_id):
        if task_id not in tasks:
            return error("Task not found", 404)
        done = body().get("done")
        if not isinstance(done, bool):
            return error("'done' must be true or false", 400)
        tasks[task_id]["done"] = done
        return jsonify(tasks[task_id])

    @app.delete("/api/tasks/<int:task_id>")
    @login_required
    def delete_task(task_id):
        if tasks.pop(task_id, None) is None:
            return error("Task not found", 404)
        return "", 204

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)
