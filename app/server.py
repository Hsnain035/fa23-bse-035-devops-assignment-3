"""Assignment Submission Portal - Flask application."""
import os
from datetime import datetime, timezone

from flask import Flask, jsonify, request

from app import storage
from app.validation import validate_submission

PUBLIC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "public"))

app = Flask(__name__, static_folder=PUBLIC_DIR, static_url_path="")


@app.route("/")
def index():
    return app.send_static_file("index.html")


@app.route("/api/submissions", methods=["GET"])
def list_submissions():
    return jsonify(storage.get_submissions()), 200


@app.route("/api/submissions", methods=["POST"])
def create_submission():
    data = request.get_json(silent=True)
    is_valid, message = validate_submission(data)
    if not is_valid:
        return jsonify({"message": message}), 400

    record = {
        "name": data["name"].strip(),
        "regNumber": data["regNumber"].strip(),
        "title": data["title"].strip(),
        "url": data["url"].strip(),
        "submittedAt": datetime.now(timezone.utc).isoformat(),
    }
    storage.save_submission(record)
    return jsonify({"message": "Submission saved successfully."}), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
