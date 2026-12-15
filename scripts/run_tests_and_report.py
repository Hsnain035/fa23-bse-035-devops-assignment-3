"""Run the automated tests and write a JSON report with the real results.

The report is written to test-report.json even when tests fail.
The exit code is 1 when any test fails, so Jenkins marks the build FAILED.
"""
import datetime
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

REPORT_FILE = "test-report.json"


class RecordingResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.details = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.details.append({"name": test.id(), "result": "PASS", "message": ""})

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.details.append({"name": test.id(), "result": "FAIL", "message": str(err[1])})

    def addError(self, test, err):
        super().addError(test, err)
        self.details.append({"name": test.id(), "result": "ERROR", "message": str(err[1])})


def git_commit():
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True)
        return out.stdout.strip()
    except Exception:
        return "unknown"


def main():
    suite = unittest.defaultTestLoader.discover("tests", pattern="test_*.py", top_level_dir=ROOT)
    runner = unittest.TextTestRunner(resultclass=RecordingResult, verbosity=2)
    result = runner.run(suite)

    total = result.testsRun
    failed = len(result.failures) + len(result.errors)
    passed = total - failed

    report = {
        "job_name": os.getenv("JOB_NAME", "local-run"),
        "build_number": os.getenv("BUILD_NUMBER", "0"),
        "agent_name": os.getenv("NODE_NAME", "local"),
        "commit_sha": git_commit(),
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "total_tests": total,
        "passed_tests": passed,
        "failed_tests": failed,
        "overall_status": "PASS" if failed == 0 else "FAIL",
        "tests": result.details,
    }

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4)

    print(f"\nReport written to {REPORT_FILE}")
    print(json.dumps(report, indent=4))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
