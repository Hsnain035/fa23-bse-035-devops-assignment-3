"""Local report receiver. Run it on your own computer (outside Docker).

Listens on 0.0.0.0:5001 and accepts POST /report with the JSON test report.
The newest report is saved as report.json and a copy is kept in received_reports/.
"""
import json
import os
from datetime import datetime

from flask import Flask, jsonify, request

app = Flask(__name__)
LATEST_FILE = "report.json"
HISTORY_DIR = "received_reports"


@app.route("/", methods=["GET"])
def health():
    return jsonify({"service": "report receiver", "endpoint": "POST /report"})


@app.route("/report", methods=["POST"])
def receive_report():
    data = request.get_json(force=True, silent=True)
    if data is None:
        return jsonify({"error": "Invalid JSON"}), 400

    os.makedirs(HISTORY_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    build = data.get("build_number", "x")
    status = data.get("overall_status", "UNKNOWN")

    with open(LATEST_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
    with open(os.path.join(HISTORY_DIR, f"{stamp}-build{build}-{status}.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

    print(f"[received] build #{build} status={status} "
          f"passed={data.get('passed_tests')} failed={data.get('failed_tests')} "
          f"commit={str(data.get('commit_sha'))[:8]}")
    return jsonify({"status": "success", "message": "Report saved"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
