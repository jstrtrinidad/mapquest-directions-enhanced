// 3Bytes Route Planner - Jenkins CI pipeline
// Runs the pytest suite whenever new commits reach GitHub.
// Trigger: GitHub webhook (if Jenkins is reachable from GitHub) or Poll SCM every minute.
// The tests fake every Graphhopper and Webex call, so no API keys are needed here.
//
// Optional: add Jenkins credentials WEBEX_BOT_TOKEN and WEBEX_ROOM_ID (Secret text)
// to also post the build result to the team's Webex room.

pipeline {
    agent any

    triggers {
        pollSCM('* * * * *')          // check GitHub for new commits every minute
    }

    options {
        timestamps()
        timeout(time: 10, unit: 'MINUTES')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Set up Python') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Run unit tests') {
            steps {
                sh '''
                    . .venv/bin/activate
                    python -m pytest -v --junitxml=test-results.xml
                '''
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'test-results.xml'
        }
        success {
            echo 'All tests passed - safe to merge into main.'
        }
        failure {
            echo 'Tests failed - fix them before merging.'
        }
    }
}
