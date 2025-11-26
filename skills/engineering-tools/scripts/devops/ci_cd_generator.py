#!/usr/bin/env python3
"""
CI/CD Pipeline Generator for Engineering Team - Senior DevOps
Generates CI/CD pipelines for GitHub Actions, GitLab CI, Jenkins, and CircleCI.
"""

import os
import json
import argparse
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime


class CICDGenerator:
    """Generate CI/CD pipelines for automated workflows."""

    # Pipeline platforms
    PLATFORMS = ['github-actions', 'gitlab-ci', 'jenkins', 'circleci']

    # Workflow stages
    WORKFLOW_STAGES = {
        'build': ['install', 'compile', 'bundle'],
        'test': ['unit', 'integration', 'e2e'],
        'security': ['scan-dependencies', 'scan-code', 'scan-docker'],
        'quality': ['lint', 'typecheck', 'coverage'],
        'deploy': ['deploy-staging', 'deploy-production'],
    }

    # Environments
    ENVIRONMENTS = ['development', 'staging', 'production']

    def __init__(
        self,
        project_path: str,
        context_file: Optional[str] = None,
        verbose: bool = False
    ):
        self.project_path = Path(project_path).resolve()
        self.verbose = verbose
        self.context = self._load_context(context_file) if context_file else {}

    def _load_context(self, context_file: str) -> Dict[str, Any]:
        """Load context from orchestrator or previous skills."""
        try:
            with open(context_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            if self.verbose:
                print(f"Warning: Could not load context file: {e}")
            return {}

    def detect_project_type(self) -> Dict[str, Any]:
        """Detect project type and configuration."""
        project_info = {
            'type': 'unknown',
            'runtime': 'node',
            'has_tests': False,
            'has_docker': False,
            'package_manager': 'npm',
        }

        # Check for package.json
        if (self.project_path / 'package.json').exists():
            project_info['runtime'] = 'node'

            # Detect package manager
            if (self.project_path / 'pnpm-lock.yaml').exists():
                project_info['package_manager'] = 'pnpm'
            elif (self.project_path / 'yarn.lock').exists():
                project_info['package_manager'] = 'yarn'

            # Check for tests
            try:
                with open(self.project_path / 'package.json') as f:
                    pkg = json.load(f)
                    scripts = pkg.get('scripts', {})
                    if 'test' in scripts or 'test:e2e' in scripts:
                        project_info['has_tests'] = True
            except:
                pass

        # Check for Python
        elif (self.project_path / 'pyproject.toml').exists() or (self.project_path / 'requirements.txt').exists():
            project_info['runtime'] = 'python'
            project_info['package_manager'] = 'pip'

        # Check for Docker
        if (self.project_path / 'Dockerfile').exists():
            project_info['has_docker'] = True

        return project_info

    def generate_github_actions(
        self,
        workflows: Optional[List[str]] = None,
        environments: Optional[List[str]] = None,
        require_approval: bool = True
    ) -> Dict[str, str]:
        """Generate GitHub Actions workflows."""
        files = {}

        workflows = workflows or ['build', 'test', 'deploy']
        environments = environments or self.ENVIRONMENTS

        # Generate main CI workflow
        if 'build' in workflows or 'test' in workflows:
            files['.github/workflows/ci.yml'] = self._generate_github_ci_workflow()

        # Generate deployment workflow
        if 'deploy' in workflows:
            files['.github/workflows/deploy.yml'] = self._generate_github_deploy_workflow(
                environments, require_approval
            )

        # Generate security workflow
        if 'security' in workflows:
            files['.github/workflows/security.yml'] = self._generate_github_security_workflow()

        # Generate release workflow
        files['.github/workflows/release.yml'] = self._generate_github_release_workflow()

        return files

    def _generate_github_ci_workflow(self) -> str:
        """Generate GitHub Actions CI workflow."""
        project_info = self.detect_project_type()
        pkg_manager = project_info['package_manager']

        install_cmd = {
            'npm': 'npm ci',
            'yarn': 'yarn install --frozen-lockfile',
            'pnpm': 'pnpm install --frozen-lockfile',
        }.get(pkg_manager, 'npm ci')

        return f"""name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]

concurrency:
  group: ${{{{ github.workflow }}}}-${{{{ github.ref }}}}
  cancel-in-progress: true

jobs:
  build:
    runs-on: ubuntu-latest

    strategy:
      matrix:
        node-version: [20.x, 22.x]

    steps:
      - uses: actions/checkout@v4

      - name: Setup Node.js ${{{{ matrix.node-version }}}}
        uses: actions/setup-node@v4
        with:
          node-version: ${{{{ matrix.node-version }}}}
          cache: '{pkg_manager}'

      - name: Install dependencies
        run: {install_cmd}

      - name: Lint
        run: npm run lint

      - name: Type check
        run: npm run typecheck

      - name: Build
        run: npm run build

      - name: Upload build artifacts
        uses: actions/upload-artifact@v3
        with:
          name: build-${{{{ matrix.node-version }}}}
          path: |
            dist/
            .next/
          retention-days: 7

  test:
    runs-on: ubuntu-latest
    needs: build

    steps:
      - uses: actions/checkout@v4

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '22'
          cache: '{pkg_manager}'

      - name: Install dependencies
        run: {install_cmd}

      - name: Run unit tests
        run: npm run test:coverage

      - name: Upload coverage to Codecov
        uses: codecov/codecov-action@v3
        with:
          token: ${{{{ secrets.CODECOV_TOKEN }}}}
          files: ./coverage/coverage-final.json
          flags: unittests
          name: codecov-umbrella

  e2e:
    runs-on: ubuntu-latest
    needs: build

    steps:
      - uses: actions/checkout@v4

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '22'
          cache: '{pkg_manager}'

      - name: Install dependencies
        run: {install_cmd}

      - name: Install Playwright
        run: npx playwright install --with-deps

      - name: Run E2E tests
        run: npm run test:e2e

      - name: Upload test results
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: playwright-report
          path: playwright-report/
          retention-days: 30
"""

    def _generate_github_deploy_workflow(self, environments: List[str], require_approval: bool) -> str:
        """Generate GitHub Actions deployment workflow."""
        project_info = self.detect_project_type()
        pkg_manager = project_info['package_manager']

        workflow = f"""name: Deploy

on:
  push:
    branches: [main]
  workflow_dispatch:
    inputs:
      environment:
        description: 'Environment to deploy to'
        required: true
        type: choice
        options:
          - staging
          - production

jobs:
"""

        for env in environments:
            if env == 'development':
                continue

            approval = 'true' if env == 'production' and require_approval else 'false'

            workflow += f"""
  deploy-{env}:
    runs-on: ubuntu-latest
    environment:
      name: {env}
      url: https://{env}.example.com
    """

            if env == 'production':
                workflow += """needs: deploy-staging
    """

            workflow += f"""
    steps:
      - uses: actions/checkout@v4

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '22'
          cache: '{pkg_manager}'

      - name: Install dependencies
        run: {pkg_manager} install

      - name: Build for {env}
        run: npm run build
        env:
          NODE_ENV: production
          NEXT_PUBLIC_ENV: {env}

      - name: Deploy to {env}
        run: |
          echo "Deploying to {env}..."
          # Add deployment commands here (e.g., Vercel, AWS, etc.)

      - name: Verify deployment
        run: |
          curl -f https://{env}.example.com/api/health || exit 1

      - name: Notify deployment success
        if: success()
        uses: slackapi/slack-github-action@v1
        with:
          payload: |
            {{
              "text": "Deployment to {env} succeeded! :rocket:",
              "blocks": [
                {{
                  "type": "section",
                  "text": {{
                    "type": "mrkdwn",
                    "text": "Deployment to *{env}* succeeded! :rocket:\\n*Commit*: ${{{{ github.sha }}}}\\n*Author*: ${{{{ github.actor }}}}"
                  }}
                }}
              ]
            }}
        env:
          SLACK_WEBHOOK_URL: ${{{{ secrets.SLACK_WEBHOOK_URL }}}}

      - name: Notify deployment failure
        if: failure()
        uses: slackapi/slack-github-action@v1
        with:
          payload: |
            {{
              "text": "Deployment to {env} failed! :x:",
              "blocks": [
                {{
                  "type": "section",
                  "text": {{
                    "type": "mrkdwn",
                    "text": "Deployment to *{env}* failed! :x:\\n*Commit*: ${{{{ github.sha }}}}\\n*Author*: ${{{{ github.actor }}}}"
                  }}
                }}
              ]
            }}
        env:
          SLACK_WEBHOOK_URL: ${{{{ secrets.SLACK_WEBHOOK_URL }}}}
"""

        return workflow

    def _generate_github_security_workflow(self) -> str:
        """Generate GitHub Actions security workflow."""
        return """name: Security

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]
  schedule:
    - cron: '0 0 * * 0'  # Weekly on Sunday

jobs:
  dependency-scan:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v4

      - name: Run npm audit
        run: npm audit --audit-level=moderate

      - name: Run Snyk
        uses: snyk/actions/node@master
        env:
          SNYK_TOKEN: ${{ secrets.SNYK_TOKEN }}
        with:
          args: --severity-threshold=high

  code-scan:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v4

      - name: Initialize CodeQL
        uses: github/codeql-action/init@v2
        with:
          languages: javascript, typescript

      - name: Perform CodeQL Analysis
        uses: github/codeql-action/analyze@v2

  container-scan:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v4

      - name: Build Docker image
        run: docker build -t app:latest .

      - name: Run Trivy vulnerability scanner
        uses: aquasecurity/trivy-action@master
        with:
          image-ref: app:latest
          format: 'sarif'
          output: 'trivy-results.sarif'
          severity: 'CRITICAL,HIGH'

      - name: Upload Trivy results to GitHub Security
        uses: github/codeql-action/upload-sarif@v2
        with:
          sarif_file: 'trivy-results.sarif'

  secret-scan:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: TruffleHog OSS
        uses: trufflesecurity/trufflehog@main
        with:
          path: ./
          base: ${{ github.event.repository.default_branch }}
          head: HEAD
"""

    def _generate_github_release_workflow(self) -> str:
        """Generate GitHub Actions release workflow."""
        return """name: Release

on:
  push:
    tags:
      - 'v*'

jobs:
  release:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '22'

      - name: Install dependencies
        run: npm ci

      - name: Build
        run: npm run build

      - name: Generate changelog
        id: changelog
        run: |
          git log $(git describe --tags --abbrev=0 HEAD^)..HEAD --pretty=format:"* %s (%h)" > CHANGELOG.md
          echo "CHANGELOG<<EOF" >> $GITHUB_OUTPUT
          cat CHANGELOG.md >> $GITHUB_OUTPUT
          echo "EOF" >> $GITHUB_OUTPUT

      - name: Create Release
        uses: actions/create-release@v1
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        with:
          tag_name: ${{ github.ref }}
          release_name: Release ${{ github.ref }}
          body: ${{ steps.changelog.outputs.CHANGELOG }}
          draft: false
          prerelease: false

      - name: Build Docker image
        run: |
          docker build -t app:${{ github.ref_name }} .
          docker tag app:${{ github.ref_name }} app:latest

      - name: Push to container registry
        run: |
          echo "${{ secrets.REGISTRY_PASSWORD }}" | docker login -u "${{ secrets.REGISTRY_USERNAME }}" --password-stdin
          docker push app:${{ github.ref_name }}
          docker push app:latest
"""

    def generate_gitlab_ci(
        self,
        workflows: Optional[List[str]] = None,
        environments: Optional[List[str]] = None
    ) -> Dict[str, str]:
        """Generate GitLab CI configuration."""
        project_info = self.detect_project_type()

        gitlab_ci = """stages:
  - build
  - test
  - security
  - deploy

variables:
  NODE_VERSION: "22"
  DOCKER_DRIVER: overlay2
  DOCKER_TLS_CERTDIR: "/certs"

.node_template: &node_template
  image: node:${NODE_VERSION}
  before_script:
    - npm ci --cache .npm --prefer-offline

cache:
  key: ${CI_COMMIT_REF_SLUG}
  paths:
    - .npm/
    - node_modules/

# Build stage
build:
  <<: *node_template
  stage: build
  script:
    - npm run lint
    - npm run typecheck
    - npm run build
  artifacts:
    paths:
      - dist/
      - .next/
    expire_in: 1 week

# Test stage
test:unit:
  <<: *node_template
  stage: test
  script:
    - npm run test:coverage
  coverage: '/All files[^|]*\\|[^|]*\\s+([\\d\\.]+)/'
  artifacts:
    reports:
      coverage_report:
        coverage_format: cobertura
        path: coverage/cobertura-coverage.xml

test:e2e:
  <<: *node_template
  stage: test
  image: mcr.microsoft.com/playwright:v1.40.0-focal
  script:
    - npm ci
    - npx playwright install
    - npm run test:e2e
  artifacts:
    when: always
    paths:
      - playwright-report/
    expire_in: 30 days

# Security stage
security:dependencies:
  <<: *node_template
  stage: security
  script:
    - npm audit --audit-level=moderate
  allow_failure: true

security:container:
  stage: security
  image: docker:latest
  services:
    - docker:dind
  script:
    - docker build -t $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA .
    - docker run --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy image $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA
  allow_failure: true

# Deploy stages
deploy:staging:
  <<: *node_template
  stage: deploy
  environment:
    name: staging
    url: https://staging.example.com
  script:
    - echo "Deploying to staging..."
    - npm run build
    # Add deployment commands
  only:
    - develop

deploy:production:
  <<: *node_template
  stage: deploy
  environment:
    name: production
    url: https://example.com
  script:
    - echo "Deploying to production..."
    - npm run build
    # Add deployment commands
  when: manual
  only:
    - main
"""

        return {'.gitlab-ci.yml': gitlab_ci}

    def generate_jenkins(self) -> Dict[str, str]:
        """Generate Jenkins pipeline."""
        jenkinsfile = """pipeline {
    agent any

    environment {
        NODE_VERSION = '22'
        DOCKER_REGISTRY = 'registry.example.com'
    }

    options {
        buildDiscarder(logRotator(numToKeepStr: '10'))
        disableConcurrentBuilds()
        timeout(time: 1, unit: 'HOURS')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                nodejs(nodeJSInstallationName: "Node ${NODE_VERSION}") {
                    sh 'npm ci'
                }
            }
        }

        stage('Lint & Type Check') {
            parallel {
                stage('Lint') {
                    steps {
                        nodejs(nodeJSInstallationName: "Node ${NODE_VERSION}") {
                            sh 'npm run lint'
                        }
                    }
                }
                stage('Type Check') {
                    steps {
                        nodejs(nodeJSInstallationName: "Node ${NODE_VERSION}") {
                            sh 'npm run typecheck'
                        }
                    }
                }
            }
        }

        stage('Build') {
            steps {
                nodejs(nodeJSInstallationName: "Node ${NODE_VERSION}") {
                    sh 'npm run build'
                }
            }
        }

        stage('Test') {
            parallel {
                stage('Unit Tests') {
                    steps {
                        nodejs(nodeJSInstallationName: "Node ${NODE_VERSION}") {
                            sh 'npm run test:coverage'
                        }
                    }
                    post {
                        always {
                            publishHTML([
                                reportDir: 'coverage',
                                reportFiles: 'index.html',
                                reportName: 'Coverage Report'
                            ])
                        }
                    }
                }
                stage('E2E Tests') {
                    steps {
                        nodejs(nodeJSInstallationName: "Node ${NODE_VERSION}") {
                            sh 'npx playwright install'
                            sh 'npm run test:e2e'
                        }
                    }
                }
            }
        }

        stage('Security Scan') {
            steps {
                nodejs(nodeJSInstallationName: "Node ${NODE_VERSION}") {
                    sh 'npm audit --audit-level=moderate'
                }
            }
        }

        stage('Build Docker Image') {
            when {
                branch 'main'
            }
            steps {
                script {
                    docker.build("${DOCKER_REGISTRY}/app:${BUILD_NUMBER}")
                }
            }
        }

        stage('Deploy') {
            when {
                branch 'main'
            }
            stages {
                stage('Deploy to Staging') {
                    steps {
                        echo 'Deploying to staging...'
                        // Add deployment commands
                    }
                }
                stage('Deploy to Production') {
                    when {
                        expression { return env.DEPLOY_TO_PRODUCTION == 'true' }
                    }
                    steps {
                        input message: 'Deploy to production?', ok: 'Deploy'
                        echo 'Deploying to production...'
                        // Add deployment commands
                    }
                }
            }
        }
    }

    post {
        success {
            slackSend(
                color: 'good',
                message: "Build Successful: ${env.JOB_NAME} #${env.BUILD_NUMBER}"
            )
        }
        failure {
            slackSend(
                color: 'danger',
                message: "Build Failed: ${env.JOB_NAME} #${env.BUILD_NUMBER}"
            )
        }
        always {
            cleanWs()
        }
    }
}
"""

        return {'Jenkinsfile': jenkinsfile}

    def generate_circleci(self) -> Dict[str, str]:
        """Generate CircleCI configuration."""
        circleci_config = """version: 2.1

orbs:
  node: circleci/node@5.1.0
  docker: circleci/docker@2.2.0

executors:
  node-executor:
    docker:
      - image: cimg/node:22.0

jobs:
  build:
    executor: node-executor
    steps:
      - checkout
      - node/install-packages:
          pkg-manager: npm
      - run:
          name: Lint
          command: npm run lint
      - run:
          name: Type Check
          command: npm run typecheck
      - run:
          name: Build
          command: npm run build
      - persist_to_workspace:
          root: .
          paths:
            - dist
            - .next

  test:
    executor: node-executor
    steps:
      - checkout
      - node/install-packages:
          pkg-manager: npm
      - run:
          name: Run Tests
          command: npm run test:coverage
      - store_test_results:
          path: test-results
      - store_artifacts:
          path: coverage

  e2e:
    executor: node-executor
    steps:
      - checkout
      - node/install-packages:
          pkg-manager: npm
      - run:
          name: Install Playwright
          command: npx playwright install --with-deps
      - run:
          name: Run E2E Tests
          command: npm run test:e2e
      - store_artifacts:
          path: playwright-report

  deploy-staging:
    executor: node-executor
    steps:
      - checkout
      - attach_workspace:
          at: .
      - run:
          name: Deploy to Staging
          command: |
            echo "Deploying to staging..."
            # Add deployment commands

  deploy-production:
    executor: node-executor
    steps:
      - checkout
      - attach_workspace:
          at: .
      - run:
          name: Deploy to Production
          command: |
            echo "Deploying to production..."
            # Add deployment commands

workflows:
  build-test-deploy:
    jobs:
      - build
      - test:
          requires:
            - build
      - e2e:
          requires:
            - build
      - deploy-staging:
          requires:
            - test
            - e2e
          filters:
            branches:
              only: develop
      - hold-production:
          type: approval
          requires:
            - deploy-staging
          filters:
            branches:
              only: main
      - deploy-production:
          requires:
            - hold-production
          filters:
            branches:
              only: main
"""

        return {'.circleci/config.yml': circleci_config}

    def save_pipelines(self, output_dir: str, files: Dict[str, str]) -> None:
        """Save generated pipeline files."""
        output_path = Path(output_dir)

        for file_path, content in files.items():
            full_path = output_path / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)

            with open(full_path, 'w') as f:
                f.write(content)

            if self.verbose:
                print(f"Created: {full_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Generate CI/CD pipelines for automated workflows'
    )
    parser.add_argument(
        'project_path',
        help='Path to the project directory'
    )
    parser.add_argument(
        '--platform',
        choices=['github-actions', 'gitlab-ci', 'jenkins', 'circleci', 'all'],
        default='github-actions',
        help='CI/CD platform'
    )
    parser.add_argument(
        '--workflows',
        nargs='+',
        choices=['build', 'test', 'security', 'deploy', 'all'],
        default=['all'],
        help='Workflows to generate'
    )
    parser.add_argument(
        '--environments',
        nargs='+',
        default=['staging', 'production'],
        help='Deployment environments'
    )
    parser.add_argument(
        '--no-approval',
        action='store_true',
        help='Disable deployment approval for production'
    )
    parser.add_argument(
        '--context-file',
        help='Path to context JSON file from orchestrator'
    )
    parser.add_argument(
        '--output',
        help='Output directory (defaults to project root)'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose output'
    )

    args = parser.parse_args()

    generator = CICDGenerator(
        args.project_path,
        context_file=args.context_file,
        verbose=args.verbose
    )

    output_dir = args.output or args.project_path
    generated_files = {}

    if 'all' in args.workflows:
        workflows = ['build', 'test', 'security', 'deploy']
    else:
        workflows = args.workflows

    if args.platform == 'github-actions' or args.platform == 'all':
        if args.verbose:
            print("Generating GitHub Actions workflows...")
        github_files = generator.generate_github_actions(
            workflows=workflows,
            environments=args.environments,
            require_approval=not args.no_approval
        )
        generated_files.update(github_files)

    if args.platform == 'gitlab-ci' or args.platform == 'all':
        if args.verbose:
            print("Generating GitLab CI configuration...")
        gitlab_files = generator.generate_gitlab_ci(
            workflows=workflows,
            environments=args.environments
        )
        generated_files.update(gitlab_files)

    if args.platform == 'jenkins' or args.platform == 'all':
        if args.verbose:
            print("Generating Jenkins pipeline...")
        jenkins_files = generator.generate_jenkins()
        generated_files.update(jenkins_files)

    if args.platform == 'circleci' or args.platform == 'all':
        if args.verbose:
            print("Generating CircleCI configuration...")
        circleci_files = generator.generate_circleci()
        generated_files.update(circleci_files)

    generator.save_pipelines(output_dir, generated_files)

    print("\n" + "=" * 64)
    print("CI/CD PIPELINES GENERATED")
    print("=" * 64)
    print(f"📁 Output directory: {output_dir}")
    print(f"📝 Files created: {len(generated_files)}")
    print(f"⚙️  Platform: {args.platform}")
    print(f"🔄 Workflows: {', '.join(workflows)}")
    print("=" * 64)


if __name__ == '__main__':
    main()
