# Assignment Submission Portal - Jenkins CI (CSC418 Assignment 3)

Student: Hasnain Ahmad | Registration No: FA23-BSE-035

A small Flask web app where students submit their assignment link. Every push to GitHub is
tested automatically by a Jenkins pipeline that runs on a Jenkins **Agent** (Docker container)
while the Jenkins **Controller** (another container) only schedules and records builds.

## Project structure

| Path | Purpose |
|------|---------|
| `app/` | Flask app (`server.py`), validation rules, JSON-file storage |
| `public/index.html` | Submission form and saved-submissions table |
| `tests/` | Automated tests (3 required cases) |
| `scripts/run_tests_and_report.py` | Runs the tests and writes `test-report.json` with real results |
| `receiver/receiver.py` | Local report receiver (port 5001, runs outside Docker) |
| `agent/Dockerfile` | Jenkins agent image with Python, git and curl |
| `Jenkinsfile` | Declarative pipeline (7 stages) |

## Run the app locally

```bash
python -m venv venv
venv\Scripts\activate          # Windows (Linux/macOS: source venv/bin/activate)
pip install -r requirements.txt
python -m app.server           # open http://localhost:5000
```

## Run the tests

```bash
python -m unittest discover -s tests -v      # plain test run
python scripts/run_tests_and_report.py       # tests + test-report.json
```

The exit code is 1 when any test fails. The JSON report contains total, passed and failed counts
and one entry per test.

## Start the local report receiver (before running the pipeline)

```bash
pip install flask
python receiver/receiver.py
```

It listens on `0.0.0.0:5001`. Jenkins sends reports to `http://host.docker.internal:5001/report`.
The latest report is saved as `report.json`, and a copy of every report goes to `received_reports/`.

## Jenkins setup with Docker (names use the registration number `fa23-bse-035`)

| Component | Name |
|-----------|------|
| Controller container | `fa23-bse-035-jenkins-controller` |
| Agent container | `fa23-bse-035-jenkins-agent` |
| Agent node name and label | `fa23-bse-035-linux` |
| Pipeline job | `fa23-bse-035-assignment-pipeline` |
| Controller volume | `fa23-bse-035-jenkins-home` |
| Agent workspace volume | `fa23-bse-035-agent-workspace` |
| Docker network | `fa23-bse-035-jenkins-network` |

```powershell
docker network create fa23-bse-035-jenkins-network
docker volume create fa23-bse-035-jenkins-home
docker volume create fa23-bse-035-agent-workspace

docker run -d --name fa23-bse-035-jenkins-controller `
  --network fa23-bse-035-jenkins-network --cpus 2 --memory 2g -p 8080:8080 `
  -v fa23-bse-035-jenkins-home:/var/jenkins_home jenkins/jenkins:lts-jdk17

docker exec fa23-bse-035-jenkins-controller cat /var/jenkins_home/secrets/initialAdminPassword
```

In Jenkins (`http://localhost:8080`):

1. Install the suggested plugins and create the admin user.
2. Manage Jenkins > Nodes > **Built-In Node** > set *Number of executors* to `0`.
3. Nodes > **New Node** `fa23-bse-035-linux` (Permanent Agent), remote root `/home/jenkins/agent`,
   label `fa23-bse-035-linux`, usage "Only build jobs with label expressions matching this node",
   launch method "Launch agent by connecting it to the controller" (WebSocket on). Copy the secret.
4. Build and start the agent:

```powershell
docker build -t fa23-bse-035-agent-image .\agent

docker run -d --name fa23-bse-035-jenkins-agent `
  --network fa23-bse-035-jenkins-network --cpus 1 --memory 1g `
  -v fa23-bse-035-agent-workspace:/home/jenkins/agent `
  -e JENKINS_URL=http://fa23-bse-035-jenkins-controller:8080 `
  -e JENKINS_AGENT_NAME=fa23-bse-035-linux `
  -e JENKINS_SECRET=<SECRET_FROM_NODE_PAGE> `
  -e JENKINS_WEB_SOCKET=true `
  -e JENKINS_AGENT_WORKDIR=/home/jenkins/agent `
  fa23-bse-035-agent-image
```

5. New Item `fa23-bse-035-assignment-pipeline` (Pipeline):
   - Build Triggers: **Poll SCM** with schedule `* * * * *`
   - Pipeline script from SCM, Git, this repository URL, branch `*/main`, script path `Jenkinsfile`

## Pipeline stages

1. **Checkout**: gets the revision that triggered the build
2. **Environment Check**: prints job name, build number and agent name
3. **Install Dependencies**: creates a virtualenv and installs `requirements.txt`
4. **Test**: runs the unit tests (a failure marks the build FAILED)
5. **Generate Report**: writes `test-report.json` from the real test results
6. **Archive Artifacts**: stores the report in Jenkins
7. **Send Report**: POSTs the report to the local receiver, also for failed builds

## Monitoring and demonstration commands

```powershell
docker ps
docker stats --no-stream
docker stop fa23-bse-035-jenkins-agent      # the next build waits in the queue
docker start fa23-bse-035-jenkins-agent     # the queued build runs
docker exec fa23-bse-035-jenkins-agent ls /home/jenkins/agent/workspace
```

## Pass, fail and fix demonstration

1. Push the working code and show a successful build.
2. In `app/validation.py` change `return False, "Invalid submission URL."` to `return True, "OK"`,
   then push. One test fails, the build is FAILED and the failed report reaches the receiver.
3. Restore the original line and push. The build is successful and `report.json` is updated.
