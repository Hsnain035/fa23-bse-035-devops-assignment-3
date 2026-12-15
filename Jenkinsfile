pipeline {
    agent { label 'fa23-bse-035-linux' }

    environment {
        RECEIVER_URL = 'http://host.docker.internal:5001/report'
    }

    stages {
        stage('Checkout') {
            steps {
                // Retrieves the exact revision that triggered this build
                checkout scm
            }
        }

        stage('Environment Check') {
            steps {
                sh '''
                    echo "Job name     : $JOB_NAME"
                    echo "Build number : $BUILD_NUMBER"
                    echo "Agent name   : $NODE_NAME"
                    echo "Workspace    : $WORKSPACE"
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                // A failing test marks the build FAILED but the pipeline keeps going
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '. venv/bin/activate && python -m unittest discover -s tests -v'
                }
            }
        }

        stage('Generate Report') {
            steps {
                // Writes test-report.json from the real test run (exit code 1 if tests fail)
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '. venv/bin/activate && python scripts/run_tests_and_report.py'
                }
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'test-report.json', allowEmptyArchive: true, fingerprint: true
            }
        }

        stage('Send Report') {
            steps {
                // Runs after every build, including failed ones
                sh '''
                    curl -sS --fail --max-time 20 -X POST \
                         -H "Content-Type: application/json" \
                         --data @test-report.json "$RECEIVER_URL"
                '''
            }
        }
    }
}
