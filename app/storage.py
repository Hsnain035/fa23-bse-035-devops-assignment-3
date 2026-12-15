"""Tiny JSON-file storage for submissions."""
import json
import os

STORAGE_FILE = os.environ.get("SUBMISSIONS_FILE", os.path.join("data", "submissions.json"))


def get_submissions():
    if not os.path.exists(STORAGE_FILE):
        return []
    try:
        with open(STORAGE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return []


def save_submission(submission):
    folder = os.path.dirname(STORAGE_FILE)
    if folder:
        os.makedirs(folder, exist_ok=True)
    submissions = get_submissions()
    submissions.append(submission)
    with open(STORAGE_FILE, "w", encoding="utf-8") as f:
        json.dump(submissions, f, indent=4)
