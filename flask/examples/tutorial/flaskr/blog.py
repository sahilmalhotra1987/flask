from __future__ import annotations

from flask import Blueprint
from flask import flash
from flask import g
from flask import redirect
from flask import render_template
from flask import request
from flask import url_for
from werkzeug.exceptions import abort

from .auth import login_required
from .db import get_db

bp = Blueprint("blog", __name__)


def get_post(id, check_author=True):
    """Get a post and its author by id.

    Checks that the id exists and optionally that the current user is
    the author.

    :param id: id of post to get
    :param check_author: require the current user to be the author
    :return: the post with author information
    :raise 404: if a post with the given id doesn't exist
    :raise 403: if the current user isn't the author
    """
    post = (
        get_db()
        .execute(
            "SELECT p.id, title, body, created, author_id, username"
            " FROM post p JOIN user u ON p.author_id = u.id"
            " WHERE p.id = ?",
            (id,),
        )
        .fetchone()
    )

    if post is None:
        abort(404, f"Post id {id} doesn't exist.")

    if check_author and post["author_id"] != g.user["id"]:
        abort(403)

    return post


def get_comment(id, check_author=True):
    """Get a comment by id, optionally checking author.

    :param id: id of comment to get
    :param check_author: require the current user to be the author
    :return: the comment row
    :raise 404: if not found
    :raise 403: if not author

    .. versionadded:: 3.2
    """
    comment = (
        get_db()
        .execute(
            "SELECT c.*, u.username FROM comment c JOIN user u ON c.author_id = u.id WHERE c.id = ?",
            (id,),
        )
        .fetchone()
    )
    if comment is None:
        abort(404, f"Comment id {id} doesn't exist.")
    if check_author and comment["author_id"] != g.user["id"]:
        abort(403)
    return comment


def get_comment_thread(post_id):
    """Fetch all comments for a post, organized as a nested tree.

    :param post_id: id of post
    :return: list of root comments, each with .replies[]

    .. versionadded:: 3.2
    """
    comments = get_db().execute(
        "SELECT c.*, u.username FROM comment c JOIN user u ON c.author_id = u.id WHERE c.post_id = ? ORDER BY c.parent_id, c.created",
        (post_id,)
    ).fetchall()
    by_id = {c["id"]: dict(c, replies=[]) for c in comments}
    roots = [by_id[c["id"]] for c in comments if c["parent_id"] is None]
    for c in comments:
        if c["parent_id"] and c["parent_id"] in by_id:
            by_id[c["parent_id"]]["replies"].append(by_id[c["id"]])
    return roots


@bp.route("/post/<int:id>")
def post_detail(id):
    """Show a single post and its comment thread."""
    post = get_post(id, check_author=False)
    comments = get_comment_thread(id)
    return render_template("blog/post.html", post=post, comments=comments)


@bp.route("/post/<int:post_id>/comment", methods=("POST",))
@login_required
def create_comment(post_id):
    """Create a new comment or reply on a post."""
    get_post(post_id, check_author=False)
    body = request.form["body"]
    parent_id_raw = request.form.get("parent_id")
    parent_id: int | None = int(parent_id_raw) if parent_id_raw and parent_id_raw.isdigit() else None
    if parent_id is not None:
        valid = get_db().execute(
            "SELECT id FROM comment WHERE id = ? AND post_id = ?", (parent_id, post_id)
        ).fetchone()
        if valid is None:
            parent_id = None
    if not body:
        flash("Comment body is required.")
    else:
        db = get_db()
        db.execute(
            "INSERT INTO comment (post_id, author_id, parent_id, body) VALUES (?, ?, ?, ?)",
            (post_id, g.user["id"], parent_id, body),
        )
        db.commit()
    return redirect(url_for("blog.post_detail", id=post_id))


@bp.route("/comment/<int:id>/edit", methods=("GET", "POST"))
@login_required
def edit_comment(id):
    """Edit own comment."""
    comment = get_comment(id)
    if comment["is_deleted"]:
        abort(403)
    if request.method == "POST":
        body = request.form["body"]
        if not body:
            flash("Comment body is required.")
        else:
            db = get_db()
            db.execute(
                "UPDATE comment SET body = ?, modified = CURRENT_TIMESTAMP WHERE id = ?",
                (body, id),
            )
            db.commit()
            return redirect(url_for("blog.post_detail", id=comment["post_id"]))
    return render_template("blog/comment_form.html", comment=comment)


@bp.route("/comment/<int:id>/delete", methods=("POST",))
@login_required
def delete_comment(id):
    """Soft-delete own comment."""
    comment = get_comment(id)
    db = get_db()
    db.execute(
        "UPDATE comment SET is_deleted = 1 WHERE id = ?",
        (id,),
    )
    db.commit()
    return redirect(url_for("blog.post_detail", id=comment["post_id"]))


@bp.route("/comment/<int:id>/hide", methods=("POST",))
@login_required
def hide_comment(id):
    """Post author can hide any comment on their post."""
    comment = get_comment(id, check_author=False)
    get_post(comment["post_id"], check_author=True)
    db = get_db()
    db.execute(
        "UPDATE comment SET is_hidden = 1 WHERE id = ?",
        (id,),
    )
    db.commit()
    return redirect(url_for("blog.post_detail", id=comment["post_id"]))


@bp.route("/")
def index():
    """Show all the posts, most recent first."""
    db = get_db()
    posts = db.execute(
        "SELECT p.id, title, body, created, author_id, username"
        " FROM post p JOIN user u ON p.author_id = u.id"
        " ORDER BY created DESC"
    ).fetchall()
    return render_template("blog/index.html", posts=posts)


@bp.route("/create", methods=("GET", "POST"))
@login_required
def create():
    """Create a new post for the current user."""
    if request.method == "POST":
        title = request.form["title"]
        body = request.form["body"]
        error = None

        if not title:
            error = "Title is required."

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "INSERT INTO post (title, body, author_id) VALUES (?, ?, ?)",
                (title, body, g.user["id"]),
            )
            db.commit()
            return redirect(url_for("blog.index"))

    return render_template("blog/create.html")


@bp.route("/<int:id>/update", methods=("GET", "POST"))
@login_required
def update(id):
    """Update a post if the current user is the author."""
    post = get_post(id)

    if request.method == "POST":
        title = request.form["title"]
        body = request.form["body"]
        error = None

        if not title:
            error = "Title is required."

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "UPDATE post SET title = ?, body = ? WHERE id = ?", (title, body, id)
            )
            db.commit()
            return redirect(url_for("blog.index"))

    return render_template("blog/update.html", post=post)


@bp.route("/<int:id>/delete", methods=("POST",))
@login_required
def delete(id):
    """Delete a post.

    Ensures that the post exists and that the logged in user is the
    author of the post.
    """
    get_post(id)
    db = get_db()
    db.execute("DELETE FROM post WHERE id = ?", (id,))
    db.commit()
    return redirect(url_for("blog.index"))
