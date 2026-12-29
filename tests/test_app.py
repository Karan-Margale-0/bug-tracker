import pytest

from app import create_app

BUG = {"title": "Cart total is wrong", "steps": "1. Add two items\n2. Open the cart", "severity": "High"}


@pytest.fixture
def client(tmp_path):
    """Every test gets its own empty database."""
    return create_app(tmp_path / "test.db").test_client()


@pytest.fixture
def bug(client):
    return client.post("/api/bugs", json=BUG).get_json()


# API

def test_new_bug_is_open_by_default(bug):
    assert bug["title"] == BUG["title"]
    assert bug["status"] == "Open"


@pytest.mark.parametrize(
    "change, field",
    [({"title": "  "}, "title"), ({"title": "x" * 121}, "title"), ({"steps": ""}, "steps"),
     ({"severity": "Huge"}, "severity"), ({"status": "Lost"}, "status")],
)
def test_bad_values_are_refused(client, change, field):
    response = client.post("/api/bugs", json={**BUG, **change})
    assert response.status_code == 400
    assert list(response.get_json()["errors"]) == [field]
    assert client.get("/api/bugs").get_json() == []


def test_status_change_keeps_the_other_fields(client, bug):
    response = client.patch(f"/api/bugs/{bug['id']}", json={"status": "Closed"})
    assert response.get_json() == {**bug, "status": "Closed"}


def test_filters_work_together(client, bug):
    client.post("/api/bugs", json={**BUG, "title": "Logo is blurry", "severity": "Low"})
    found = client.get("/api/bugs?search=cart&severity=High&status=Open").get_json()
    assert [b["title"] for b in found] == ["Cart total is wrong"]
    assert client.get("/api/bugs?search=cart&severity=Low&status=Closed").get_json() == []


def test_closed_bugs_go_last_and_serious_ones_first(client):
    for title, severity, status in (("a", "Critical", "Closed"), ("b", "Low", "Open"), ("c", "High", "Open")):
        client.post("/api/bugs", json={**BUG, "title": title, "severity": severity, "status": status})
    assert [b["title"] for b in client.get("/api/bugs").get_json()] == ["c", "b", "a"]


def test_deleted_bug_is_gone(client, bug):
    assert client.delete(f"/api/bugs/{bug['id']}").status_code == 204
    assert client.get(f"/api/bugs/{bug['id']}").status_code == 404


def test_body_that_is_not_json_is_refused(client):
    assert client.post("/api/bugs", data="hello").status_code == 400


def test_search_text_is_not_run_as_sql(client, bug):
    assert client.get("/api/bugs", query_string={"search": "' OR 1=1 --"}).get_json() == []


# Web pages

def test_report_a_bug_with_the_form(client):
    page = client.post("/bugs/new", data=BUG, follow_redirects=True)
    assert b"Cart total is wrong" in page.data


def test_form_keeps_what_was_typed_when_something_is_missing(client):
    page = client.post("/bugs/new", data={**BUG, "steps": ""})
    assert page.status_code == 400
    assert b"Add the steps to reproduce" in page.data
    assert b"Cart total is wrong" in page.data


def test_edit_and_comment(client, bug):
    client.post(f"/bugs/{bug['id']}/edit", data={**BUG, "title": "New title", "status": "Closed"})
    page = client.post(f"/bugs/{bug['id']}/comments", data={"body": "Retested, works now"}, follow_redirects=True)
    assert b"New title" in page.data
    assert b"Retested, works now" in page.data


def test_html_in_a_title_is_shown_as_text(client):
    client.post("/api/bugs", json={**BUG, "title": "<script>alert(1)</script>"})
    assert b"<script>alert(1)" not in client.get("/").data


@pytest.mark.parametrize("path", ["/bugs/99", "/bugs/99/edit", "/api/bugs/99"])
def test_missing_bug_gives_404(client, path):
    assert client.get(path).status_code == 404
