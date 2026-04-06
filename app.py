import functools
from flask import Flask, render_template, request, redirect, url_for, abort, session
from database import init_db, get_db
from models import Post

app = Flask(__name__)
app.secret_key = "change-this-in-production"

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "password"


def login_required(view):
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["logged_in"] = True
            next_url = request.args.get("next") or url_for("index")
            return redirect(next_url)
        error = "Invalid username or password."
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/")
def index():
    db = get_db()
    posts = Post.get_all(db)
    return render_template("index.html", posts=posts)


@app.route("/post/<int:post_id>")
def view_post(post_id):
    db = get_db()
    post = Post.get_by_id(db, post_id)
    if post is None:
        abort(404)
    return render_template("post.html", post=post)


@app.route("/post/new", methods=["GET", "POST"])
@login_required
def create_post():
    if request.method == "POST":
        title = request.form["title"].strip()
        content = request.form["content"].strip()
        author = request.form["author"].strip()
        if not title or not content:
            return render_template("form.html", error="Title and content are required.", post=None)
        db = get_db()
        post_id = Post.create(db, title, content, author or "Anonymous")
        return redirect(url_for("view_post", post_id=post_id))
    return render_template("form.html", post=None, error=None)


@app.route("/post/<int:post_id>/edit", methods=["GET", "POST"])
@login_required
def edit_post(post_id):
    db = get_db()
    post = Post.get_by_id(db, post_id)
    if post is None:
        abort(404)
    if request.method == "POST":
        title = request.form["title"].strip()
        content = request.form["content"].strip()
        author = request.form["author"].strip()
        if not title or not content:
            return render_template("form.html", error="Title and content are required.", post=post)
        Post.update(db, post_id, title, content, author or "Anonymous")
        return redirect(url_for("view_post", post_id=post_id))
    return render_template("form.html", post=post, error=None)


@app.route("/post/<int:post_id>/delete", methods=["POST"])
@login_required
def delete_post(post_id):
    db = get_db()
    Post.delete(db, post_id)
    return redirect(url_for("index"))


@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404


# running main functions
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
