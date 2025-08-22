pipeline {
  agent any
  options { timestamps(); ansiColor('xterm') }
  environment {
    VENV = "venv"
    PYTEST_REPORT = "reports/pytest.xml"
  }
  stages {
    stage('Checkout') {
      steps {
        checkout scm
      }
    }
    stage('Setup Python venv') {
      steps {
        sh '''
          python3 -m venv ${VENV}
          . ${VENV}/bin/activate
          python -m pip install --upgrade pip
        '''
      }
    }
    stage('Install Deps') {
      steps {
        sh '''
          . ${VENV}/bin/activate
          pip install -r requirements.txt
        '''
      }
    }
    stage('Unit Tests') {
      steps {
        sh '''
          . ${VENV}/bin/activate
          mkdir -p reports
          pytest -q --junitxml=${PYTEST_REPORT}
        '''
      }
    }
    stage('Archive Artifacts') {
      steps {
        junit allowEmptyResults: true, testResults: 'reports/pytest.xml'
        archiveArtifacts artifacts: 'reports/**', onlyIfSuccessful: true
      }
    }
    stage('Deploy (SSH to Server)') {
      when { branch 'main' }
      steps {
        sshagent(credentials: ['GITSHOP_SSH']) {
          sh '''
            # Sync code to server (adjust user@host)
            rsync -avz --delete --exclude "venv" ./ ubuntu@YOUR_SERVER_IP_OR_DNS:/opt/gitshop/
            # Remote setup & restart via systemd
            ssh ubuntu@YOUR_SERVER_IP_OR_DNS 'bash -s' <<'EOF'
              set -e
              sudo mkdir -p /opt/gitshop
              sudo chown -R $USER:$USER /opt/gitshop
              cd /opt/gitshop
              python3 -m venv venv
              . venv/bin/activate
              pip install --upgrade pip
              pip install -r requirements.txt
              sudo cp deploy/systemd/gitshop.service /etc/systemd/system/gitshop.service
              sudo systemctl daemon-reload
              sudo systemctl enable gitshop
              sudo systemctl restart gitshop
              sudo systemctl status gitshop --no-pager -l || true
            EOF
          '''
        }
      }
    }
  }
  post {
    always {
      echo 'Pipeline complete.'
    }
  }
}
