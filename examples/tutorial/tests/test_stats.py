from flaskr.db import get_db


def _count_views(app, **filters):
    with app.app_context():
        db = get_db()
        query = "SELECT COUNT(id) FROM page_view"
        args = []
        clauses = []
        for key, value in filters.items():
            clauses.append(f"{key} = ?")
            args.append(value)
        if clauses:
            query += " WHERE " + " AND ".join(clauses)
        return db.execute(query, args).fetchone()[0]


def test_index_records_anonymous_view(client, app):
    assert client.get("/").status_code == 200

    with app.app_context():
        row = get_db().execute(
            "SELECT endpoint, path, user_id FROM page_view"
        ).fetchone()

    assert row["endpoint"] == "blog.index"
    assert row["path"] == "/"
    assert row["user_id"] is None


def test_index_records_logged_in_view(client, auth, app):
    auth.login()
    assert client.get("/").status_code == 200

    with app.app_context():
        row = get_db().execute(
            "SELECT endpoint, path, user_id FROM page_view"
            " WHERE endpoint = 'blog.index'"
        ).fetchone()

    assert row["path"] == "/"
    assert row["user_id"] == 1


def test_static_and_post_are_not_recorded(client, auth, app):
    auth.login()
    static = client.get("/static/style.css")
    assert static.status_code == 200
    static.close()
    client.post("/create", data={"title": "created", "body": ""})

    assert _count_views(app) == 0


def test_stats_login_required(client):
    response = client.get("/stats")
    assert response.headers["Location"] == "/auth/login"


def test_stats_shows_totals_without_recording(client, auth, app):
    client.get("/")
    auth.login()
    client.get("/")

    before = _count_views(app)
    response = client.get("/stats")
    after = _count_views(app)

    assert response.status_code == 200
    assert before == after
    assert b"Total views" in response.data
    assert b"2" in response.data
    assert b"Anonymous" in response.data
    assert b"Logged in" in response.data
    assert b"By page" in response.data
    assert b"By day" in response.data
    assert b"Index" in response.data
