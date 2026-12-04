pipeline {
    agent any

    options {
        timeout(time: 120, unit: 'MINUTES')
    }

    environment {
        IMAGE     = 'app-vulnerable'
        CONTAINER = 'app-test'
        APP_URL   = 'http://app-test:5000'
        SONAR_KEY = 'app-vulnerable-devsecops'
    }

    stages {

        stage('Build') {
            steps {
                echo 'Construyendo la imagen Docker de la aplicacion...'
                sh 'docker build -t $IMAGE:latest .'
            }
        }

        stage('Test') {
            steps {
                echo 'Ejecutando pruebas unitarias...'
                sh 'docker run --rm $IMAGE:latest python -m unittest -v'
            }
        }

        stage('Analyze') {
            steps {
                echo 'Analisis estatico con SonarQube...'
                script {
                    def scannerHome = tool 'SonarScanner'
                    withSonarQubeEnv('SonarQube') {
                        sh "${scannerHome}/bin/sonar-scanner -Dsonar.projectKey=${env.SONAR_KEY} -Dsonar.projectName=${env.SONAR_KEY} -Dsonar.sources=. -Dsonar.exclusions=**/*.html"
                    }
                }
            }
        }

        stage('Deploy') {
            steps {
                echo 'Desplegando la aplicacion en el entorno de prueba...'
                sh '''
                    docker rm -f $CONTAINER || true
                    docker run -d --name $CONTAINER --network devsecops-net -p 5000:5000 $IMAGE:latest
                    for i in $(seq 1 15); do
                        if curl -s -o /dev/null $APP_URL/; then
                            echo "Aplicacion lista"
                            exit 0
                        fi
                        sleep 2
                    done
                    echo "La aplicacion no respondio"
                    exit 1
                '''
            }
        }

        stage('Security Test') {
            stages {
                stage('Dependency-Check') {
                    steps {
                        echo 'Analisis de dependencias con OWASP Dependency-Check...'
                        dependencyCheck additionalArguments: '--scan . --format HTML --format XML --enableExperimental --data /var/jenkins_home/odc-data',
                                        odcInstallation: 'Dependency-Check',
                                        nvdCredentialsId: 'nvd-api-key'
                        dependencyCheckPublisher pattern: 'dependency-check-report.xml'
                    }
                }

                stage('OWASP ZAP') {
                    steps {
                        echo 'Analisis dinamico con OWASP ZAP...'
                        sh '''
                            docker rm -f zap-scan || true
                            docker run --name zap-scan --network devsecops-net ghcr.io/zaproxy/zaproxy:stable \
                              sh -c "mkdir -p /zap/wrk && zap-full-scan.py -t $APP_URL/hello?name=test -r zap-report.html -m 1 -I" || true
                            docker cp zap-scan:/zap/wrk/zap-report.html zap-report.html || true
                            docker rm -f zap-scan || true
                        '''
                        publishHTML(target: [
                            allowMissing: true,
                            alwaysLinkToLastBuild: true,
                            keepAll: true,
                            reportDir: '.',
                            reportFiles: 'zap-report.html',
                            reportName: 'Reporte OWASP ZAP'
                        ])
                    }
                }
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'dependency-check-report.*, zap-report.html', allowEmptyArchive: true
        }
    }
}
