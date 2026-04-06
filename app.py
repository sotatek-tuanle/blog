from flask import Flask, render_template, request, redirect, url_for, abort
from database import init_db, get_db
from models import Post

app = Flask(__name__)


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
