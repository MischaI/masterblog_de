import json
import os
from flask import Flask, request, render_template, redirect, url_for

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "data", "blogs.json")

@app.route("/")
def index():
    with open(JSON_PATH, "r", encoding="utf-8") as datei:
        blog_posts = json.load(datei)

    return render_template("index.html", posts=blog_posts)

@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        # 1. Bestehende Blogposts aus der JSON-Datei laden
        with open(JSON_PATH, "r", encoding="utf-8") as datei:
            blog_posts = json.load(datei)

        # 2. Neue ID berechnen (höchste vorhandene ID + 1, falls Liste nicht leer)
        neue_id = max([post["id"] for post in blog_posts], default=0) + 1

        # 3. Neuen Beitrag aus den Formulardaten zusammenbauen
        neuer_post = {
            "id": neue_id,
            "author": request.form.get("author"),
            "title": request.form.get("title"),
            "content": request.form.get("content"),
            "likes": 0
        }

        # 4. Zur Liste hinzufügen und zurück in die JSON-Datei schreiben
        blog_posts.append(neuer_post)
        with open(JSON_PATH, "w", encoding="utf-8") as datei:
            json.dump(blog_posts, datei, indent=2, ensure_ascii=False)
        return redirect(url_for('index'))

    return render_template('add.html')

@app.route('/delete/<int:post_id>')
def delete(post_id):
    # 1. Bestehende Blogposts aus der JSON-Datei laden
    with open(JSON_PATH, "r", encoding="utf-8") as datei:
        blog_posts = json.load(datei)

    # 2. Neue Dictionary wird erstellt, wo die übergebene id nicht mehr vorhanden
    blog_posts = [post for post in blog_posts if post["id"] != post_id]

    # 3. Zurück in die JSON-Datei schreiben
    with open(JSON_PATH, "w", encoding="utf-8") as datei:
        json.dump(blog_posts, datei, indent=2, ensure_ascii=False)

    return redirect(url_for('index'))


def fetch_post_by_id(post_id):
    with open(JSON_PATH, "r", encoding="utf-8") as datei:
        blog_posts = json.load(datei)
        return next((post for post in blog_posts if post["id"] == post_id), None)


@app.route('/update/<int:post_id>', methods=['GET', 'POST'])
def update(post_id):
    # Fetch the blog posts from the JSON file
    post = fetch_post_by_id(post_id)
    if post is None:
        # Post not found
        return "Post not found", 404

    if request.method == 'POST':
        with open(JSON_PATH, "r", encoding="utf-8") as datei:
            blog_posts = json.load(datei)

        for item in blog_posts:
            if item["id"] == post_id:
                item["author"] = request.form.get("author")
                item["title"] = request.form.get("title")
                item["content"] = request.form.get("content")
                break

        with open(JSON_PATH, "w", encoding="utf-8") as datei:
            json.dump(blog_posts, datei, indent=2, ensure_ascii=False)
        return redirect(url_for('index'))

    # Else, it's a GET request
    # So display the update.html page
    return render_template('update.html', post=post)


@app.route('/like/<int:post_id>')
def like(post_id):
    post = fetch_post_by_id(post_id)
    if post is None:
        return "Post not found", 404

    with open(JSON_PATH, "r", encoding="utf-8") as datei:
        blog_posts = json.load(datei)

    for item in blog_posts:
        if item["id"] == post_id:
            item["likes"] = item.get("likes", 0) + 1
            break

    with open(JSON_PATH, "w", encoding="utf-8") as datei:
        json.dump(blog_posts, datei, indent=2, ensure_ascii=False)

    # Springt nach dem Redirect direkt wieder zum gelikten Post
    return redirect(url_for('index', _anchor=f"post-{post_id}"))


if __name__ == "__main__":
    app.run(debug=True)
