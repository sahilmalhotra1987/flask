import pytest

from flaskr.db import get_db


def test_index(client, auth):
    response = client.get("/")
    assert b"Log In" in response.data
    assert b"Register" in response.data

    auth.login()
    response = client.get("/")
    assert b"test title" in response.data
    assert b"by test on 2018-01-01" in response.data
    assert b"test\nbody" in response.data
    assert b'href="/1/update"' in response.data


@pytest.mark.parametrize("path", ("/create", "/1/update", "/1/delete"))
def test_login_required(client, path):
    response = client.post(path)
    assert response.headers["Location"] == "/auth/login"


def test_author_required(app, client, auth):
    # change the post author to another user
    with app.app_context():
        db = get_db()
        db.execute("UPDATE post SET author_id = 2 WHERE id = 1")
        db.commit()

    auth.login()
    # current user can't modify other user's post
    assert client.post("/1/update").status_code == 403
    assert client.post("/1/delete").status_code == 403
    # current user doesn't see edit link
    assert b'href="/1/update"' not in client.get("/").data


@pytest.mark.parametrize("path", ("/2/update", "/2/delete"))
def test_exists_required(client, auth, path):
    auth.login()
    assert client.post(path).status_code == 404


def test_create(client, auth, app):
    auth.login()
    assert client.get("/create").status_code == 200
    client.post("/create", data={"title": "created", "body": ""})

    with app.app_context():
        db = get_db()
        count = db.execute("SELECT COUNT(id) FROM post").fetchone()[0]
        assert count == 2


def test_update(client, auth, app):
    auth.login()
    assert client.get("/1/update").status_code == 200
    client.post("/1/update", data={"title": "updated", "body": ""})

    with app.app_context():
        db = get_db()
        post = db.execute("SELECT * FROM post WHERE id = 1").fetchone()
        assert post["title"] == "updated"


@pytest.mark.parametrize("path", ("/create", "/1/update"))
def test_create_update_validate(client, auth, path):
    auth.login()
    response = client.post(path, data={"title": "", "body": ""})
    assert b"Title is required." in response.data


def test_delete(client, auth, app):
    auth.login()
    response = client.post("/1/delete")
    assert response.headers["Location"] == "/"

    with app.app_context():
        db = get_db()
        post = db.execute("SELECT * FROM post WHERE id = 1").fetchone()
        assert post is None


# --- Comment System Tests ---
def test_comment_create(client, auth, app):
    auth.login()
    client.post("/post/1/comment", data={"body": "great post!"})
    with app.app_context():
        comment = get_db().execute("SELECT * FROM comment WHERE post_id = 1 AND body = 'great post!' ").fetchone()
        assert comment is not None
        assert comment["author_id"] == 1
        assert comment["parent_id"] is None


@pytest.mark.parametrize("parent_id", (1, None))
def test_comment_reply(client, auth, app, parent_id):
    auth.login()
    client.post("/post/1/comment", data={"body": "reply", "parent_id": parent_id})
    with app.app_context():
        comment = get_db().execute("SELECT * FROM comment WHERE body = 'reply' ORDER BY created DESC LIMIT 1").fetchone()
        assert comment["parent_id"] == parent_id

def test_comment_author_required(app, client, auth):
    with app.app_context():
        db = get_db()
        db.execute("UPDATE comment SET author_id = 2 WHERE id = 1")
        db.commit()
    auth.login()
    assert client.post("/comment/1/edit", data={"body": "x"}).status_code == 403
    assert client.post("/comment/1/delete").status_code == 403

@pytest.mark.parametrize("path", (
    "/post/1/comment",
    "/comment/1/edit",
    "/comment/1/delete",
))
def test_comment_login_required(client, path):
    response = client.post(path)
    assert "/auth/login" in response.headers["Location"]

def test_comment_update(client, auth, app):
    auth.login()
    client.post("/comment/1/edit", data={"body": "edited comment"})
    with app.app_context():
        comment = get_db().execute("SELECT body FROM comment WHERE id = 1").fetchone()
        assert comment["body"] == "edited comment"

def test_comment_delete(client, auth, app):
    auth.login()
    client.post("/comment/1/delete")
    with app.app_context():
        comment = get_db().execute("SELECT is_deleted FROM comment WHERE id = 1").fetchone()
        assert comment["is_deleted"] == 1

def test_comment_hide_by_post_author(app, client, auth):
    # User 1 is post author of post 1
    auth.login(username="test")
    client.post("/comment/2/hide")
    with app.app_context():
        comment = get_db().execute("SELECT is_hidden FROM comment WHERE id = 2").fetchone()
        assert comment["is_hidden"] == 1
