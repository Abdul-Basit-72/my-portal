import json
import os

from flask import Flask, redirect, render_template, request

app = Flask(__name.khan__)


def get_file():
    folder = os.environ.get("DATA_DIR", "data")
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, "submissions.json")


def load_submissions():
    if not os.path.exists(get_file()):
        return []
    with open(get_file()) as file:
        return json.load(file)


def save_submission(submission):
    submissions = load_submissions()
    submissions.append(submission)
    with open(get_file(), "w") as file:
        json.dump(submissions, file, indent=2)


@app.get("/")
def home():
    return render_template("index.html", submissions=load_submissions(), error="")


@app.post("/submit")
def submit():
    name = request.form.get("name", "").strip()
    reg_no = request.form.get("reg_no", "").strip()
    title = request.form.get("title", "").strip()
    url = request.form.get("url", "").strip()

    error = ""
    if not name:
        error = "Name is required"
    elif not reg_no:
        error = "Registration number is required"
    elif not title:
        error = "Assignment title is required"
    elif not url.startswith(("http://", "https://")):
        error = "Invalid submission URL"

    if error:
        return render_template("index.html", submissions=load_submissions(), error=error), 400

    save_submission({"name": name, "reg_no": reg_no, "title": title, "url": url})
    return redirect("/")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)