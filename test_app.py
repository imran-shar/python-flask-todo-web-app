"""Tests for the Flask To-Do Web App (Day 19).

Uses Flask's built-in test client - no server needs to run.
Each test gets a fresh temporary todos.json file.
"""

import json
import os
import tempfile
import unittest

from app import app


class TodoAppTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.todo_file = os.path.join(self.tmp.name, "todos.json")
        app.config["TODO_FILE"] = self.todo_file
        app.testing = True
        self.client = app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def _add(self, title, expect=302):
        resp = self.client.post("/add", data={"title": title})
        self.assertEqual(resp.status_code, expect)
        return resp

    def _tasks(self):
        with open(self.todo_file, encoding="utf-8") as f:
            return json.load(f)["tasks"]

    # --- homepage ---

    def test_homepage_loads(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"My To-Dos", resp.data)
        self.assertIn(b"Add a new task", resp.data)

    def test_homepage_empty_message(self):
        resp = self.client.get("/")
        self.assertIn(b"No tasks here yet", resp.data)
        self.assertIn(b"0 of 0 done", resp.data)

    def test_homepage_shows_added_task(self):
        self._add("Buy milk")
        resp = self.client.get("/")
        self.assertIn(b"Buy milk", resp.data)

    # --- adding tasks ---

    def test_add_task_redirects_home(self):
        resp = self._add("Buy milk")
        self.assertIn("/", resp.headers["Location"])

    def test_add_task_persists_in_json(self):
        self._add("Buy milk")
        self.assertTrue(os.path.exists(self.todo_file))
        tasks = self._tasks()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["title"], "Buy milk")
        self.assertFalse(tasks[0]["done"])

    def test_add_empty_title_rejected(self):
        resp = self.client.post("/add", data={"title": ""})
        self.assertEqual(resp.status_code, 400)
        self.assertEqual(self._tasks() if os.path.exists(self.todo_file) else [], [])

    def test_add_whitespace_title_rejected(self):
        resp = self.client.post("/add", data={"title": "   "})
        self.assertEqual(resp.status_code, 400)

    def test_add_strips_surrounding_whitespace(self):
        self._add("  Read book  ")
        self.assertEqual(self._tasks()[0]["title"], "Read book")

    def test_add_multiple_tasks_get_incrementing_ids(self):
        self._add("Task one")
        self._add("Task two")
        self._add("Task three")
        ids = [t["id"] for t in self._tasks()]
        self.assertEqual(ids, [1, 2, 3])

    def test_add_via_get_not_allowed(self):
        resp = self.client.get("/add")
        self.assertEqual(resp.status_code, 405)

    # --- toggling ---

    def test_toggle_marks_done(self):
        self._add("Buy milk")
        resp = self.client.post("/toggle/1")
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(self._tasks()[0]["done"])

    def test_toggle_twice_marks_not_done(self):
        self._add("Buy milk")
        self.client.post("/toggle/1")
        self.client.post("/toggle/1")
        self.assertFalse(self._tasks()[0]["done"])

    def test_toggle_missing_id_404(self):
        resp = self.client.post("/toggle/99")
        self.assertEqual(resp.status_code, 404)

    def test_toggle_via_get_not_allowed(self):
        self._add("Buy milk")
        resp = self.client.get("/toggle/1")
        self.assertEqual(resp.status_code, 405)

    def test_toggle_preserves_other_tasks(self):
        self._add("Task one")
        self._add("Task two")
        self.client.post("/toggle/2")
        tasks = self._tasks()
        self.assertFalse(tasks[0]["done"])
        self.assertTrue(tasks[1]["done"])

    def test_done_counter_updates(self):
        self._add("Task one")
        self._add("Task two")
        self.client.post("/toggle/1")
        resp = self.client.get("/")
        self.assertIn(b"1 of 2 done", resp.data)

    # --- deleting ---

    def test_delete_removes_task(self):
        self._add("Buy milk")
        resp = self.client.post("/delete/1")
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(self._tasks(), [])
        page = self.client.get("/")
        self.assertNotIn(b"Buy milk", page.data)

    def test_delete_missing_id_404(self):
        resp = self.client.post("/delete/99")
        self.assertEqual(resp.status_code, 404)

    def test_delete_leaves_other_tasks(self):
        self._add("Task one")
        self._add("Task two")
        self.client.post("/delete/1")
        tasks = self._tasks()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["title"], "Task two")

    # --- filters ---

    def test_filter_active_hides_done(self):
        self._add("Task one")
        self._add("Task two")
        self.client.post("/toggle/1")
        resp = self.client.get("/?filter=active")
        self.assertNotIn(b"Task one", resp.data)
        self.assertIn(b"Task two", resp.data)

    def test_filter_done_hides_active(self):
        self._add("Task one")
        self._add("Task two")
        self.client.post("/toggle/1")
        resp = self.client.get("/?filter=done")
        self.assertIn(b"Task one", resp.data)
        self.assertNotIn(b"Task two", resp.data)

    def test_filter_all_shows_both(self):
        self._add("Task one")
        self._add("Task two")
        self.client.post("/toggle/1")
        resp = self.client.get("/?filter=all")
        self.assertIn(b"Task one", resp.data)
        self.assertIn(b"Task two", resp.data)

    def test_invalid_filter_falls_back_to_all(self):
        self._add("Task one")
        resp = self.client.get("/?filter=bogus")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Task one", resp.data)

    # --- JSON api ---

    def test_api_empty_list(self):
        resp = self.client.get("/api/todos")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json(), [])

    def test_api_returns_added_tasks(self):
        self._add("Buy milk")
        self._add("Read book")
        resp = self.client.get("/api/todos")
        data = resp.get_json()
        self.assertEqual(len(data), 2)
        self.assertEqual(data[0]["title"], "Buy milk")
        self.assertEqual(data[1]["title"], "Read book")

    # --- safety & persistence ---

    def test_html_in_title_is_escaped(self):
        self._add("<script>alert(1)</script>")
        resp = self.client.get("/")
        self.assertNotIn(b"<script>alert(1)</script>", resp.data)
        self.assertIn(b"&lt;script&gt;", resp.data)

    def test_tasks_visible_to_a_second_client(self):
        self._add("Buy milk")
        other = app.test_client()
        resp = other.get("/")
        self.assertIn(b"Buy milk", resp.data)

    def test_next_id_survives_restart(self):
        self._add("Task one")
        self._add("Task two")
        self.client.post("/delete/1")
        self._add("Task three")
        ids = [t["id"] for t in self._tasks()]
        self.assertEqual(ids, [2, 3])


if __name__ == "__main__":
    unittest.main()
