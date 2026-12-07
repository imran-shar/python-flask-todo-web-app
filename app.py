"""Flask To-Do Web App - Day 19 of the daily mini projects.

A small web app: add tasks, mark them done, delete them, filter the list.
Tasks are stored in a JSON file (todos.json) so they survive restarts.

Run:
    pip install -r requirements.txt
    python app.py          (then open http://127.0.0.1:5000)
    # or: flask --app app run
"""

import json
import os

from flask import Flask, abort, jsonify, redirect, render_template, request, url_for

app = Flask(__name__)
app.config["TODO_FILE"] = os.environ.get(
    "TODO_FILE", os.path.join(os.path.dirname(__file__), "todos.json")
)


def _load():
    """Read the task store; start empty if the file does not exist yet."""
    path = app.config["TODO_FILE"]
    if not os.path.exists(path):
        return {"next_id": 1, "tasks": []}
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return {"next_id": data.get("next_id", 1), "tasks": data.get("tasks", [])}


def _save(data):
    path = app.config["TODO_FILE"]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def _find(data, task_id):
    for task in data["tasks"]:
        if task["id"] == task_id:
            return task
    return None


@app.route("/")
def index():
    data = _load()
    wanted = request.args.get("filter", "all")
    if wanted == "active":
        tasks = [t for t in data["tasks"] if not t["done"]]
    elif wanted == "done":
        tasks = [t for t in data["tasks"] if t["done"]]
    else:
        wanted = "all"
        tasks = data["tasks"]
    total = len(data["tasks"])
    done = sum(1 for t in data["tasks"] if t["done"])
    return render_template(
        "index.html", tasks=tasks, filter=wanted, total=total, done=done
    )


@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title", "").strip()
    if not title:
        return "Task title is required.", 400
    data = _load()
    data["tasks"].append({"id": data["next_id"], "title": title, "done": False})
    data["next_id"] += 1
    _save(data)
    return redirect(url_for("index"))


@app.route("/toggle/<int:task_id>", methods=["POST"])
def toggle(task_id):
    data = _load()
    task = _find(data, task_id)
    if task is None:
        abort(404)
    task["done"] = not task["done"]
    _save(data)
    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete(task_id):
    data = _load()
    task = _find(data, task_id)
    if task is None:
        abort(404)
    data["tasks"].remove(task)
    _save(data)
    return redirect(url_for("index"))


@app.route("/api/todos")
def api_todos():
    """JSON list of all tasks (handy for scripts and for testing)."""
    return jsonify(_load()["tasks"])


if __name__ == "__main__":
    app.run(debug=True)
