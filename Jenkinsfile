pipeline {
    agent any

    triggers {
        githubPush()
    }

    options {
        disableConcurrentBuilds()
    }

    environment {
        TAG = "${env.BUILD_NUMBER}"
    }

    stages {
        stage('Versions') {
            steps {
                sh 'docker version'
                sh 'docker compose version'
            }
        }

        stage('Build') {
            steps {
                sh 'rm -rf reports && mkdir reports'
                sh 'docker build -t my-portal:$TAG .'
            }
        }

        stage('Test with Docker') {
            steps {
                sh 'docker run --name docker-test-$TAG my-portal:$TAG python -m pytest -v --junitxml=/tmp/result.xml'
            }
            post {
                always {
                    sh 'docker cp docker-test-$TAG:/tmp/result.xml reports/docker.xml || true'
                    sh 'docker rm -f docker-test-$TAG || true'
                }
            }
        }

        stage('Test with Compose') {
            steps {
                sh 'docker compose run --name compose-test-$TAG -T test python -m pytest -v --junitxml=/tmp/result.xml'
            }
            post {
                always {
                    sh 'docker cp compose-test-$TAG:/tmp/result.xml reports/compose.xml || true'
                    sh 'docker rm -f compose-test-$TAG || true'
                }
            }
        }

        stage('Deploy') {
            steps {
                sh 'docker compose up -d --no-build portal'
            }
        }

        stage('Health Check') {
            steps {
                sh 'docker compose up -d --no-build --wait --wait-timeout 90 portal'
                sh 'curl --fail --silent --show-error --output /dev/null --write-out "HTTP status: %{http_code}" http://host.docker.internal:5000/'
            }
        }

        stage('Push Image') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub', usernameVariable: 'HUB_USER', passwordVariable: 'HUB_TOKEN')]) {
                    sh 'echo "$HUB_TOKEN" | docker login -u "$HUB_USER" --password-stdin'
                    sh 'docker tag my-portal:$TAG "$HUB_USER/my-portal:$GIT_COMMIT"'
                    sh 'docker push "$HUB_USER/my-portal:$GIT_COMMIT"'
                }
            }
            post {
                always {
                    sh 'docker logout || true'
                }
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'reports/*.xml'
        }
    }
}
