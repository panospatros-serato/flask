from datetime import datetime

from flask import Blueprint
from flask import g
from flask import render_template
from flask import request

from .auth import login_required
from .db import get_db

bp = Blueprint("stats", __name__)

ENDPOINT_LABELS = {
    "blog.index": "Index",
    "blog.create": "New post",
    "blog.update": "Edit",
    "auth.login": "Log In",
    "auth.register": "Register",
    "auth.logout": "Log Out",
    "hello": "Hello",
}


@bp.after_app_request
def record_page_view(response):
    """Record a page view for successful HTML GET responses."""
    if (
        request.method != "GET"
        or response.status_code != 200
        or not response.mimetype
        or not response.mimetype.startswith("text/html")
        or request.endpoint is None
        or request.endpoint == "static"
        or request.endpoint.startswith("static.")
        or request.endpoint == "stats.index"
    ):
        return response

    user_id = None if g.user is None else g.user["id"]
    try:
        db = get_db()
        db.execute(
            "INSERT INTO page_view (viewed, endpoint, path, user_id)"
            " VALUES (?, ?, ?, ?)",
            (
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                request.endpoint,
                request.path,
                user_id,
            ),
        )
        db.commit()
    except Exception:
        # Recording must not turn a successful page into an error response.
        pass
    return response


@bp.route("/stats")
@login_required
def index():
    """Show aggregate page-view statistics."""
    db = get_db()

    total = db.execute("SELECT COUNT(id) FROM page_view").fetchone()[0]
    anonymous = db.execute(
        "SELECT COUNT(id) FROM page_view WHERE user_id IS NULL"
    ).fetchone()[0]
    logged_in = db.execute(
        "SELECT COUNT(id) FROM page_view WHERE user_id IS NOT NULL"
    ).fetchone()[0]

    by_endpoint = db.execute(
        "SELECT endpoint, COUNT(id) AS views FROM page_view"
        " GROUP BY endpoint ORDER BY views DESC"
    ).fetchall()
    by_page = [
        {
            "label": ENDPOINT_LABELS.get(row["endpoint"], row["endpoint"]),
            "views": row["views"],
            "share": (100.0 * row["views"] / total) if total else 0,
        }
        for row in by_endpoint
    ]

    by_day = db.execute(
        "SELECT date(viewed) AS day, COUNT(id) AS views FROM page_view"
        " GROUP BY day ORDER BY day DESC"
    ).fetchall()

    return render_template(
        "stats/index.html",
        total=total,
        anonymous=anonymous,
        logged_in=logged_in,
        by_page=by_page,
        by_day=by_day,
    )
