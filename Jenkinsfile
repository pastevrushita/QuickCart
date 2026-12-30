pipeline {
    agent any

    environment {
        IMAGE_NAME = 'quickcart-api'
        CONTAINER_NAME = "quickcart-ci-${BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} .'
            }
        }

        stage('Automated Tests') {
            steps {
                sh 'docker run --rm ${IMAGE_NAME}:${BUILD_NUMBER} python -m pytest -v'
            }
        }

        stage('API Health Check') {
            steps {
                sh '''
                    docker run -d \
                        --name ${CONTAINER_NAME} \
                        ${IMAGE_NAME}:${BUILD_NUMBER}

                    for i in $(seq 1 15); do
                        if docker exec ${CONTAINER_NAME} python -c \
                            "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)" 2>/dev/null; then
                            echo "API health check passed"
                            exit 0
                        fi
                        sleep 2
                    done

                    echo "API health check failed"
                    exit 1
                '''
            }
        }
    }

    post {
        always {
            sh 'docker rm -f ${CONTAINER_NAME} || true'
        }

        success {
            echo 'QuickCart CI pipeline completed successfully!'
        }

        failure {
            echo 'QuickCart CI pipeline failed. Check the stage logs.'
        }
    }
}
