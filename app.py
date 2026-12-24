"""Deliberately vulnerable training app. Run locally only. Never deploy."""
import sqlite3, subprocess  # nosec B404
import yaml
from flask import Flask, request, jsonify
import config

app = Flask(__name__)

def db():
    c = sqlite3.connect("lab.db")
    c.execute("CREATE TABLE IF NOT EXISTS users(name TEXT UNIQUE, pw TEXT)")
    return c

@app.get("/health")
def health():
    return jsonify(status="ok")

@app.post("/register")
def register():
    pw = generate_password_hash(request.form["pw"])
    with db() as c:
        c.execute("INSERT OR IGNORE INTO users VALUES(?,?)", (request.form["name"], pw))
    return "registered"

@app.get("/user")
def user():
    name = request.args.get("name", "")
    rows = db().execute("SELECT name FROM users WHERE name=?", (name,)).fetchall()
    return jsonify(rows)

@app.get("/hello")
def hello():
    return f"<h1>Hello {escape(request.args.get('name', ''))}</h1>"

@app.get("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    try:
    ip = str(ipaddress.ip_address(host))
except ValueError:
    abort(400)
return subprocess.check_output(["ping", "-c", "1", ip])  # nosec B603 B607

@app.get("/file")
def read_file():
    with open("files/" + request.args["n"]) as f:
        return send_from_directory("files", request.args["n"])

@app.post("/import")
def import_yaml():
    return jsonify(yaml.safe_load(request.data))

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
