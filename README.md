# Bug tracker

A small web app for reporting bugs and following them until they are fixed and retested. Built with Python (Flask), SQL (SQLite), HTML, CSS and JavaScript.

![The bug list, with totals, filters and five example bugs](docs/bug-list.png)

## What it does

- Report a bug with steps to reproduce, the expected result and the actual result
- Set how serious it is, who is fixing it and its status: Open, In progress, Ready to retest or Closed
- Search and filter the list, and change a status without opening the bug
- Add comments, for example after a retest
- Works on phones as well as larger screens
- Has a JSON API, so scripts and automated tests can use it too

## How to run it

You need Python 3.10 or newer.

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python app.py

Then open http://localhost:5000. On Mac or Linux, use `.venv/bin/python` instead. The database file is created the first time you run it.

## How to run the tests

    .venv\Scripts\python -m pytest

They cover the API, the web pages, refused values, and text that tries to act as SQL or HTML.

## API

| Request | What it does |
|---|---|
| `GET /api/bugs?search=&status=&severity=` | List bugs, with optional filters |
| `POST /api/bugs` | Add a bug (`title` and `steps` are required) |
| `GET /api/bugs/<id>` | Get one bug |
| `PATCH /api/bugs/<id>` | Change any of its fields |
| `DELETE /api/bugs/<id>` | Delete it and its comments |

## How it is organised

- `app.py` has the pages, the API and the checks on submitted values
- `db.py` has all the SQL
- `schema.sql` defines the two tables
- `templates/` and `static/` hold the HTML, CSS and JavaScript

## Limits

There are no user accounts, so it is meant for one person or a small team on their own computer, not the open internet.
