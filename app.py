"""Deliberately vulnerable training app. Run locally only. Never deploy."""
import hashlib, sqlite3, subprocess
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
    pw = hashlib.md5(request.form["pw"].encode()).hexdigest()
    with db() as c:
        c.execute("INSERT OR IGNORE INTO users VALUES(?,?)", (request.form["name"], pw))
    return "registered"

@app.get("/user")
def user():
    name = request.args.get("name", "")
    rows = db().execute(f"SELECT name, pw FROM users WHERE name='{name}'").fetchall()
    return jsonify(rows)

@app.get("/hello")
def hello():
    return f"<h1>Hello {request.args.get('name', '')}</h1>"

@app.get("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    return subprocess.check_output(f"ping -c 1 {host}", shell=True)

@app.get("/file")
def read_file():
    with open("files/" + request.args["n"]) as f:
        return f.read()

@app.post("/import")
def import_yaml():
    return jsonify(yaml.load(request.data, Loader=yaml.Loader))

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
