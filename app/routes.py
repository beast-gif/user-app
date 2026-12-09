from flask import Flask, request, jsonify
from app import db

app = Flask(__name__)


@app.route("/users/<int:user_id>")
def get_user(user_id):
    row = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return jsonify(dict(row)) if row else (jsonify({"error": "not found"}), 404)
