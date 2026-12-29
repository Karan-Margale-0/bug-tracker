"""A small bug tracker: web pages for people, and a JSON API for scripts and tests."""
from pathlib import Path

from flask import Flask, abort, jsonify, redirect, render_template, request, url_for

import db


def clean(form, current=None):
    """Tidy the submitted values and check them. Returns (data, errors)."""
    current = dict(current) if current else {"severity": "Medium", "status": "Open"}
    data = {field: str(form.get(field, current.get(field, "")) or "").strip() for field in db.FIELDS}
    errors = {}
    if not data["title"]:
        errors["title"] = "Give the bug a short title."
    elif len(data["title"]) > 120:
        errors["title"] = "Keep the title under 120 characters."
    if not data["steps"]:
        errors["steps"] = "Add the steps to reproduce the bug."
    if data["severity"] not in db.SEVERITIES:
        errors["severity"] = "Choose a severity from the list."
    if data["status"] not in db.STATUSES:
        errors["status"] = "Choose a status from the list."
    return data, errors


def create_app(database="bugs.db"):
    app = Flask(__name__)
    app.config["DATABASE"] = str(Path(app.root_path) / database)
    app.teardown_appcontext(db.close)
    with app.app_context():
        db.create_tables()

    @app.context_processor
    def choices():
        return {"severities": db.SEVERITIES, "statuses": db.STATUSES}

    def find(bug_id):
        return db.get_bug(bug_id) or abort(404)

    # Web pages

    @app.get("/")
    def home():
        filters = {name: request.args.get(name, "").strip() for name in ("search", "status", "severity")}
        return render_template("list.html", bugs=db.list_bugs(**filters), counts=db.count_by_status(), filters=filters)

    @app.route("/bugs/new", methods=["GET", "POST"])
    def new_bug():
        data, errors = clean(request.form)
        if request.method == "POST" and not errors:
            return redirect(url_for("bug_page", bug_id=db.add_bug(data)))
        if request.method == "GET":
            errors = {}
        return render_template("form.html", bug=data, errors=errors, heading="Report a bug"), 400 if errors else 200

    @app.get("/bugs/<int:bug_id>")
    def bug_page(bug_id):
        return render_template("bug.html", bug=find(bug_id), comments=db.list_comments(bug_id))

    @app.route("/bugs/<int:bug_id>/edit", methods=["GET", "POST"])
    def edit_bug(bug_id):
        data, errors = clean(request.form, find(bug_id))
        if request.method == "POST" and not errors:
            db.update_bug(bug_id, data)
            return redirect(url_for("bug_page", bug_id=bug_id))
        return render_template("form.html", bug=data, errors=errors, heading="Edit bug", bug_id=bug_id), 400 if errors else 200

    @app.post("/bugs/<int:bug_id>/comments")
    def comment(bug_id):
        find(bug_id)
        body = request.form.get("body", "").strip()
        if body:
            db.add_comment(bug_id, body)
        return redirect(url_for("bug_page", bug_id=bug_id))

    @app.post("/bugs/<int:bug_id>/delete")
    def delete_bug(bug_id):
        find(bug_id)
        db.delete_bug(bug_id)
        return redirect(url_for("home"))

    # JSON API

    def read_json():
        body = request.get_json(silent=True)
        return body if isinstance(body, dict) else {}

    @app.get("/api/bugs")
    def api_list():
        filters = {name: request.args.get(name, "").strip() for name in ("search", "status", "severity")}
        return jsonify([dict(bug) for bug in db.list_bugs(**filters)])

    @app.post("/api/bugs")
    def api_add():
        data, errors = clean(read_json())
        if errors:
            return jsonify(errors=errors), 400
        return jsonify(dict(db.get_bug(db.add_bug(data)))), 201

    @app.get("/api/bugs/<int:bug_id>")
    def api_get(bug_id):
        return jsonify(dict(find(bug_id)))

    @app.patch("/api/bugs/<int:bug_id>")
    def api_update(bug_id):
        data, errors = clean(read_json(), find(bug_id))
        if errors:
            return jsonify(errors=errors), 400
        db.update_bug(bug_id, data)
        return jsonify(dict(db.get_bug(bug_id)))

    @app.delete("/api/bugs/<int:bug_id>")
    def api_delete(bug_id):
        find(bug_id)
        db.delete_bug(bug_id)
        return "", 204

    @app.errorhandler(404)
    def not_found(_error):
        if request.path.startswith("/api/"):
            return jsonify(error="Not found"), 404
        return render_template("404.html"), 404

    return app


if __name__ == "__main__":
    create_app().run()
