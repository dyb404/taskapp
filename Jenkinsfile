pipeline {
    agent any

    triggers {
        githubPush()
    }

    environment {
        APP_IMAGE   = "taskapp:${BUILD_NUMBER}"
        TEST_IMAGE  = "taskapp-selenium:${BUILD_NUMBER}"
        NETWORK     = "taskapp-net"
        DB_NAME     = "taskdb"
        DB_USER     = "taskuser"
        DB_PASSWORD = "taskpass"
        APP_PORT    = "5000"
        EMAIL_TO    = "your.email@example.com"
    }

    stages {
        stage('Checkout') {
            steps {
                git branch: 'main', url: 'https://github.com/dyb404/taskapp.git'
            }
        }

        stage('Code Linting') {
            steps {
                script {
                    docker.image('python:3.11-slim').inside('-e HOME=/tmp') {
                        def rc = sh(returnStatus: true, script: '''
                            pip install --quiet --user flake8
                            python -m flake8 app/ selenium-tests/ --tee --output-file=flake8-report.txt
                        ''')
                        if (rc != 0) {
                            error "Linting failed. See flake8-report.txt"
                        }
                    }
                }
            }
            post {
                always {
                    archiveArtifacts artifacts: 'flake8-report.txt', allowEmptyArchive: true
                }
            }
        }

        stage('Code Build') {
            steps {
                script {
                    docker.image('python:3.11-slim').inside('-e HOME=/tmp') {
                        sh '''
                            pip install --quiet --user -r app/requirements.txt
                            python -m py_compile app/app.py
                            echo "Build successful"
                        '''
                    }
                }
            }
        }

        stage('Containerized Deployment') {
            steps {
                script {
                    sh '''
                        docker rm -f taskapp-web taskapp-db || true
                        docker network create $NETWORK || true

                        docker run -d --name taskapp-db --network $NETWORK \
                            -e POSTGRES_DB=$DB_NAME \
                            -e POSTGRES_USER=$DB_USER \
                            -e POSTGRES_PASSWORD=$DB_PASSWORD \
                            postgres:16
                    '''

                    docker.build(env.APP_IMAGE, 'app')

                    sh '''
                        docker run -d --name taskapp-web --network $NETWORK \
                            -p $APP_PORT:5000 \
                            -e DB_HOST=taskapp-db \
                            -e DB_NAME=$DB_NAME \
                            -e DB_USER=$DB_USER \
                            -e DB_PASSWORD=$DB_PASSWORD \
                            $APP_IMAGE

                        for i in $(seq 1 20); do
                            if curl -sf http://localhost:$APP_PORT/health; then
                                echo " App is up on port $APP_PORT"; exit 0
                            fi
                            sleep 3
                        done
                        echo "App did not start"; docker logs taskapp-web; exit 1
                    '''
                }
            }
        }

        stage('Containerized Selenium Testing') {
            steps {
                script {
                    sh 'mkdir -p reports && rm -f reports/report.xml'
                    docker.build(env.TEST_IMAGE, 'selenium-tests')
                    def rc = sh(returnStatus: true, script: '''
                        docker run --rm --network $NETWORK \
                            -e APP_URL=http://taskapp-web:5000 \
                            -v $WORKSPACE/reports:/tests/reports \
                            $TEST_IMAGE
                    ''')
                    if (rc != 0) {
                        currentBuild.result = 'FAILURE'
                    }
                }
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'reports/report.xml'
                    archiveArtifacts artifacts: 'reports/report.xml', allowEmptyArchive: true
                }
            }
        }
    }

    post {
        always {
            emailext(
                to: "${EMAIL_TO}",
                subject: "Jenkins Build #${BUILD_NUMBER} - ${currentBuild.currentResult}: ${JOB_NAME}",
                body: """<p><b>Job:</b> ${JOB_NAME}</p>
                         <p><b>Build Number:</b> ${BUILD_NUMBER}</p>
                         <p><b>Status:</b> ${currentBuild.currentResult}</p>
                         <p><b>Build URL:</b> <a href="${env.BUILD_URL}">${env.BUILD_URL}</a></p>
                         <p>Selenium test report is attached.</p>""",
                mimeType: 'text/html',
                attachmentsPattern: 'reports/report.xml'
            )
        }
    }
}
