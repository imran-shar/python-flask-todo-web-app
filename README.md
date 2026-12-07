# Flask To-Do Web App — Day 19

A small to-do list that runs in the browser: add tasks, mark them done,
delete them, and filter the list. Tasks are saved in `todos.json`, so they
survive a restart. Day 19 of the daily mini-projects — the first web app
in the series (earlier days were command-line apps).

## Run it

```bash
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000 in your browser.

## Routes

| Route | What it does |
| --- | --- |
| `GET /` | The task list (add `?filter=active` or `?filter=done`) |
| `POST /add` | Add a task (`title` form field; empty titles are rejected) |
| `POST /toggle/<id>` | Mark a task done / not done |
| `POST /delete/<id>` | Delete a task |
| `GET /api/todos` | All tasks as JSON |

## Files

- `app.py` — the Flask app: routes + JSON-file storage
- `templates/index.html` — the page (Jinja template)
- `static/style.css` — the styling
- `test_app.py` — 28 tests using Flask's test client (no server needed)
- `requirements.txt` — Flask

## Tests

```bash
python -m unittest discover -s . -p "test_*.py" -v
```

28 tests: adding (incl. empty-title rejection), toggling, deleting,
filters, the JSON API, HTML escaping, and persistence across restarts.

## What you learn

- Flask routing (`@app.route`, GET vs POST)
- Jinja templates (`render_template`, loops, conditionals)
- HTML forms and redirects after POST
- Storing data in a JSON file
- Testing a web app with Flask's test client
