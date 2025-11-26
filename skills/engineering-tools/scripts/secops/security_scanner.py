#!/usr/bin/env python3
"""
Security Scanner for Engineering Team - Senior SecOps
Comprehensive security scanning across code, dependencies, containers, and infrastructure.
"""

import os
import json
import argparse
import subprocess
import re
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime


class SecurityScanner:
    """Comprehensive security scanner for applications and infrastructure."""

    # Severity levels
    SEVERITY_LEVELS = ['critical', 'high', 'medium', 'low', 'info']

    # Scan types
    SCAN_TYPES = [
        'code',           # SAST - Static Application Security Testing
        'dependencies',   # Dependency vulnerability scanning
        'containers',     # Container image security
        'infrastructure', # Infrastructure as Code security
        'secrets',        # Secret detection
        'web',           # Web application security
        'all'            # All scan types
    ]

    # OWASP Top 10 patterns
    OWASP_PATTERNS = {
        'sql_injection': [
            r'execute\s*\(\s*["\'].*?\+.*?["\']',
            r'query\s*\(\s*["\'].*?\+.*?["\']',
            r'SELECT.*FROM.*WHERE.*=.*\+',
        ],
        'xss': [
            r'innerHTML\s*=',
            r'document\.write\s*\(',
            r'eval\s*\(',
            r'dangerouslySetInnerHTML',
        ],
        'command_injection': [
            r'exec\s*\(',
            r'system\s*\(',
            r'os\.system',
            r'subprocess\.call.*shell\s*=\s*True',
        ],
        'path_traversal': [
            r'\.\./|\.\.',
            r'path\.join.*\.\.',
        ],
        'insecure_deserialization': [
            r'pickle\.loads',
            r'yaml\.load\s*\(',
            r'JSON\.parse',
        ],
    }

    # Hardcoded credential patterns
    CREDENTIAL_PATTERNS = {
        'aws_key': r'AKIA[0-9A-Z]{16}',
        'api_key': r'api[_-]?key["\']?\s*[:=]\s*["\'][a-zA-Z0-9]{20,}["\']',
        'password': r'password["\']?\s*[:=]\s*["\'][^"\']{8,}["\']',
        'private_key': r'-----BEGIN (RSA|DSA|EC|OPENSSH) PRIVATE KEY-----',
        'jwt': r'eyJ[A-Za-z0-9-_=]+\.eyJ[A-Za-z0-9-_=]+\.?[A-Za-z0-9-_.+/=]*',
    }

    def __init__(
        self,
        project_path: str,
        context_file: Optional[str] = None,
        verbose: bool = False
    ):
        self.project_path = Path(project_path).resolve()
        self.verbose = verbose
        self.context = self._load_context(context_file) if context_file else {}
        self.findings = []

    def _load_context(self, context_file: str) -> Dict[str, Any]:
        """Load context from orchestrator or previous skills."""
        try:
            with open(context_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            if self.verbose:
                print(f"Warning: Could not load context file: {e}")
            return {}

    def scan(
        self,
        scan_types: List[str],
        severity: Optional[List[str]] = None,
        exclude_paths: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Perform comprehensive security scanning.

        Args:
            scan_types: Types of scans to perform
            severity: Filter by severity levels
            exclude_paths: Paths to exclude from scanning

        Returns:
            Scan results with findings and recommendations
        """
        severity = severity or self.SEVERITY_LEVELS
        exclude_paths = exclude_paths or []

        if 'all' in scan_types:
            scan_types = [st for st in self.SCAN_TYPES if st != 'all']

        results = {
            'timestamp': datetime.now().isoformat(),
            'project_path': str(self.project_path),
            'scan_types': scan_types,
            'findings': {},
            'summary': {
                'total_findings': 0,
                'by_severity': {sev: 0 for sev in self.SEVERITY_LEVELS},
                'by_type': {},
            }
        }

        # Code security analysis (SAST)
        if 'code' in scan_types:
            if self.verbose:
                print("Performing code security analysis...")
            results['findings']['code'] = self._scan_code(exclude_paths)

        # Dependency scanning
        if 'dependencies' in scan_types:
            if self.verbose:
                print("Scanning dependencies...")
            results['findings']['dependencies'] = self._scan_dependencies()

        # Container security
        if 'containers' in scan_types:
            if self.verbose:
                print("Scanning containers...")
            results['findings']['containers'] = self._scan_containers()

        # Infrastructure security
        if 'infrastructure' in scan_types:
            if self.verbose:
                print("Scanning infrastructure...")
            results['findings']['infrastructure'] = self._scan_infrastructure()

        # Secrets detection
        if 'secrets' in scan_types:
            if self.verbose:
                print("Detecting secrets...")
            results['findings']['secrets'] = self._scan_secrets(exclude_paths)

        # Web application security
        if 'web' in scan_types:
            if self.verbose:
                print("Scanning web application...")
            results['findings']['web'] = self._scan_web_app()

        # Calculate summary
        results['summary'] = self._calculate_summary(results['findings'], severity)

        # Generate recommendations
        results['recommendations'] = self._generate_recommendations(results['findings'])

        return results

    def _scan_code(self, exclude_paths: List[str]) -> Dict[str, Any]:
        """Scan code for security vulnerabilities (SAST)."""
        findings = {
            'owasp_top_10': [],
            'insecure_functions': [],
            'hardcoded_secrets': [],
            'cryptographic_issues': [],
        }

        # Scan source files
        for ext in ['.js', '.ts', '.jsx', '.tsx', '.py', '.java', '.go']:
            for file_path in self.project_path.rglob(f'*{ext}'):
                if self._should_exclude(file_path, exclude_paths):
                    continue

                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()

                        # Check OWASP patterns
                        for vuln_type, patterns in self.OWASP_PATTERNS.items():
                            for pattern in patterns:
                                matches = re.finditer(pattern, content, re.IGNORECASE)
                                for match in matches:
                                    line_num = content[:match.start()].count('\n') + 1
                                    findings['owasp_top_10'].append({
                                        'type': vuln_type,
                                        'file': str(file_path.relative_to(self.project_path)),
                                        'line': line_num,
                                        'code': match.group(0),
                                        'severity': self._get_owasp_severity(vuln_type),
                                        'description': self._get_owasp_description(vuln_type),
                                    })

                        # Check for hardcoded credentials
                        for cred_type, pattern in self.CREDENTIAL_PATTERNS.items():
                            matches = re.finditer(pattern, content)
                            for match in matches:
                                line_num = content[:match.start()].count('\n') + 1
                                findings['hardcoded_secrets'].append({
                                    'type': cred_type,
                                    'file': str(file_path.relative_to(self.project_path)),
                                    'line': line_num,
                                    'severity': 'critical',
                                    'description': f'Hardcoded {cred_type} detected',
                                })

                except Exception as e:
                    if self.verbose:
                        print(f"Warning: Could not scan {file_path}: {e}")

        # Run language-specific SAST tools
        if (self.project_path / 'package.json').exists():
            findings.update(self._scan_javascript())

        if (self.project_path / 'pyproject.toml').exists() or (self.project_path / 'requirements.txt').exists():
            findings.update(self._scan_python())

        return findings

    def _scan_javascript(self) -> Dict[str, List]:
        """Scan JavaScript/TypeScript code with ESLint security plugins."""
        findings = {'eslint_security': []}

        try:
            # Check if eslint is available
            result = subprocess.run(
                ['npx', 'eslint', '--version'],
                cwd=self.project_path,
                capture_output=True,
                timeout=10
            )

            if result.returncode == 0:
                # Run ESLint with security plugin
                result = subprocess.run(
                    ['npx', 'eslint', '.', '--ext', '.js,.ts,.jsx,.tsx', '--format', 'json'],
                    cwd=self.project_path,
                    capture_output=True,
                    text=True,
                    timeout=120
                )

                if result.stdout:
                    eslint_results = json.loads(result.stdout)

                    for file_result in eslint_results:
                        for message in file_result.get('messages', []):
                            # Filter for security-related rules
                            if 'security' in message.get('ruleId', '').lower():
                                findings['eslint_security'].append({
                                    'file': file_result['filePath'],
                                    'line': message.get('line'),
                                    'rule': message.get('ruleId'),
                                    'message': message.get('message'),
                                    'severity': 'medium',
                                })

        except Exception as e:
            if self.verbose:
                print(f"Warning: JavaScript SAST failed: {e}")

        return findings

    def _scan_python(self) -> Dict[str, List]:
        """Scan Python code with Bandit."""
        findings = {'bandit': []}

        try:
            # Run Bandit
            result = subprocess.run(
                ['bandit', '-r', '.', '-f', 'json'],
                cwd=self.project_path,
                capture_output=True,
                text=True,
                timeout=120
            )

            if result.stdout:
                bandit_results = json.loads(result.stdout)

                for issue in bandit_results.get('results', []):
                    findings['bandit'].append({
                        'file': issue.get('filename'),
                        'line': issue.get('line_number'),
                        'issue': issue.get('issue_text'),
                        'severity': issue.get('issue_severity', 'medium').lower(),
                        'confidence': issue.get('issue_confidence', 'medium').lower(),
                    })

        except Exception as e:
            if self.verbose:
                print(f"Warning: Python SAST failed: {e}")

        return findings

    def _scan_dependencies(self) -> Dict[str, Any]:
        """Scan dependencies for known vulnerabilities."""
        findings = {
            'npm': [],
            'pip': [],
            'summary': {
                'total_vulnerabilities': 0,
                'by_severity': {sev: 0 for sev in self.SEVERITY_LEVELS},
            }
        }

        # Scan npm dependencies
        if (self.project_path / 'package.json').exists():
            findings['npm'] = self._scan_npm_dependencies()

        # Scan pip dependencies
        if (self.project_path / 'requirements.txt').exists():
            findings['pip'] = self._scan_pip_dependencies()

        # Calculate summary
        all_vulns = findings['npm'] + findings['pip']
        findings['summary']['total_vulnerabilities'] = len(all_vulns)

        for vuln in all_vulns:
            severity = vuln.get('severity', 'low')
            if severity in findings['summary']['by_severity']:
                findings['summary']['by_severity'][severity] += 1

        return findings

    def _scan_npm_dependencies(self) -> List[Dict[str, Any]]:
        """Scan npm dependencies."""
        vulnerabilities = []

        try:
            result = subprocess.run(
                ['npm', 'audit', '--json'],
                cwd=self.project_path,
                capture_output=True,
                text=True,
                timeout=60
            )

            if result.stdout:
                audit_data = json.loads(result.stdout)

                for vuln_name, vuln_data in audit_data.get('vulnerabilities', {}).items():
                    vulnerabilities.append({
                        'package': vuln_name,
                        'severity': vuln_data.get('severity', 'unknown'),
                        'title': vuln_data.get('via', [{}])[0].get('title', 'Unknown'),
                        'cve': vuln_data.get('via', [{}])[0].get('cve', 'N/A'),
                        'url': vuln_data.get('via', [{}])[0].get('url', ''),
                        'recommendation': vuln_data.get('fixAvailable', {}).get('name', 'No fix available'),
                    })

        except Exception as e:
            if self.verbose:
                print(f"Warning: npm audit failed: {e}")

        return vulnerabilities

    def _scan_pip_dependencies(self) -> List[Dict[str, Any]]:
        """Scan pip dependencies."""
        vulnerabilities = []

        try:
            # Use safety to check Python dependencies
            result = subprocess.run(
                ['safety', 'check', '--json'],
                cwd=self.project_path,
                capture_output=True,
                text=True,
                timeout=60
            )

            if result.stdout:
                safety_data = json.loads(result.stdout)

                for vuln in safety_data:
                    vulnerabilities.append({
                        'package': vuln[0],
                        'version': vuln[1],
                        'cve': vuln[2],
                        'description': vuln[3],
                        'severity': 'high',  # Safety doesn't provide severity
                    })

        except Exception as e:
            if self.verbose:
                print(f"Warning: pip audit failed: {e}")

        return vulnerabilities

    def _scan_containers(self) -> Dict[str, Any]:
        """Scan container images for vulnerabilities."""
        findings = {
            'images': [],
            'summary': {
                'total_vulnerabilities': 0,
                'by_severity': {sev: 0 for sev in self.SEVERITY_LEVELS},
            }
        }

        # Find Dockerfiles
        dockerfiles = list(self.project_path.rglob('Dockerfile*'))

        if not dockerfiles:
            return findings

        # Scan each Dockerfile
        for dockerfile in dockerfiles:
            if self.verbose:
                print(f"Scanning {dockerfile}...")

            # Build image name from path
            image_name = f"scan-{dockerfile.parent.name}"

            try:
                # Build image
                build_result = subprocess.run(
                    ['docker', 'build', '-t', image_name, '-f', str(dockerfile), '.'],
                    cwd=dockerfile.parent,
                    capture_output=True,
                    timeout=300
                )

                if build_result.returncode != 0:
                    if self.verbose:
                        print(f"Warning: Failed to build image for {dockerfile}")
                    continue

                # Scan with Trivy
                scan_result = subprocess.run(
                    ['trivy', 'image', '--format', 'json', image_name],
                    capture_output=True,
                    text=True,
                    timeout=300
                )

                if scan_result.stdout:
                    trivy_data = json.loads(scan_result.stdout)

                    vulnerabilities = []
                    for result in trivy_data.get('Results', []):
                        for vuln in result.get('Vulnerabilities', []):
                            vulnerabilities.append({
                                'id': vuln.get('VulnerabilityID'),
                                'package': vuln.get('PkgName'),
                                'version': vuln.get('InstalledVersion'),
                                'severity': vuln.get('Severity', 'UNKNOWN').lower(),
                                'title': vuln.get('Title', ''),
                                'description': vuln.get('Description', ''),
                            })

                    findings['images'].append({
                        'dockerfile': str(dockerfile.relative_to(self.project_path)),
                        'image': image_name,
                        'vulnerabilities': vulnerabilities,
                        'total': len(vulnerabilities),
                    })

                    # Update summary
                    findings['summary']['total_vulnerabilities'] += len(vulnerabilities)
                    for vuln in vulnerabilities:
                        severity = vuln['severity']
                        if severity in findings['summary']['by_severity']:
                            findings['summary']['by_severity'][severity] += 1

            except Exception as e:
                if self.verbose:
                    print(f"Warning: Container scan failed for {dockerfile}: {e}")

        return findings

    def _scan_infrastructure(self) -> Dict[str, Any]:
        """Scan infrastructure as code for security issues."""
        findings = {
            'terraform': [],
            'kubernetes': [],
            'docker_compose': [],
        }

        # Scan Terraform
        tf_files = list(self.project_path.rglob('*.tf'))
        if tf_files:
            findings['terraform'] = self._scan_terraform()

        # Scan Kubernetes
        k8s_files = list(self.project_path.rglob('*.yaml')) + list(self.project_path.rglob('*.yml'))
        k8s_files = [f for f in k8s_files if 'kubernetes' in str(f) or 'k8s' in str(f)]
        if k8s_files:
            findings['kubernetes'] = self._scan_kubernetes()

        # Scan Docker Compose
        compose_files = [f for f in self.project_path.rglob('docker-compose*.yml')]
        if compose_files:
            findings['docker_compose'] = self._scan_docker_compose()

        return findings

    def _scan_terraform(self) -> List[Dict[str, Any]]:
        """Scan Terraform configurations with tfsec."""
        findings = []

        try:
            result = subprocess.run(
                ['tfsec', '.', '--format', 'json'],
                cwd=self.project_path,
                capture_output=True,
                text=True,
                timeout=120
            )

            if result.stdout:
                tfsec_data = json.loads(result.stdout)

                for issue in tfsec_data.get('results', []):
                    findings.append({
                        'rule': issue.get('rule_id'),
                        'description': issue.get('description'),
                        'severity': issue.get('severity', 'MEDIUM').lower(),
                        'file': issue.get('location', {}).get('filename'),
                        'line': issue.get('location', {}).get('start_line'),
                    })

        except Exception as e:
            if self.verbose:
                print(f"Warning: Terraform scan failed: {e}")

        return findings

    def _scan_kubernetes(self) -> List[Dict[str, Any]]:
        """Scan Kubernetes manifests with kubesec."""
        findings = []

        try:
            k8s_files = list(self.project_path.rglob('*.yaml'))
            k8s_files = [f for f in k8s_files if 'kubernetes' in str(f) or 'k8s' in str(f)]

            for k8s_file in k8s_files:
                result = subprocess.run(
                    ['kubesec', 'scan', str(k8s_file)],
                    capture_output=True,
                    text=True,
                    timeout=30
                )

                if result.stdout:
                    kubesec_data = json.loads(result.stdout)

                    for report in kubesec_data:
                        for advisory in report.get('scoring', {}).get('advise', []):
                            findings.append({
                                'file': str(k8s_file.relative_to(self.project_path)),
                                'resource': report.get('object', ''),
                                'issue': advisory.get('id'),
                                'description': advisory.get('selector'),
                                'severity': 'medium',
                            })

        except Exception as e:
            if self.verbose:
                print(f"Warning: Kubernetes scan failed: {e}")

        return findings

    def _scan_docker_compose(self) -> List[Dict[str, Any]]:
        """Scan Docker Compose files for security issues."""
        findings = []

        compose_files = list(self.project_path.rglob('docker-compose*.yml'))

        for compose_file in compose_files:
            try:
                with open(compose_file) as f:
                    import yaml
                    compose_data = yaml.safe_load(f)

                    # Check for common issues
                    for service_name, service in compose_data.get('services', {}).items():
                        # Check for privileged mode
                        if service.get('privileged'):
                            findings.append({
                                'file': str(compose_file.relative_to(self.project_path)),
                                'service': service_name,
                                'issue': 'privileged_mode',
                                'description': 'Service running in privileged mode',
                                'severity': 'high',
                            })

                        # Check for host network mode
                        if service.get('network_mode') == 'host':
                            findings.append({
                                'file': str(compose_file.relative_to(self.project_path)),
                                'service': service_name,
                                'issue': 'host_network',
                                'description': 'Service using host network mode',
                                'severity': 'medium',
                            })

            except Exception as e:
                if self.verbose:
                    print(f"Warning: Docker Compose scan failed for {compose_file}: {e}")

        return findings

    def _scan_secrets(self, exclude_paths: List[str]) -> Dict[str, Any]:
        """Scan for secrets in code and git history."""
        findings = {
            'code_secrets': [],
            'git_secrets': [],
        }

        # Scan code for secrets (already done in code scan, but dedicated here)
        for ext in ['.js', '.ts', '.py', '.java', '.go', '.env', '.yml', '.yaml', '.json']:
            for file_path in self.project_path.rglob(f'*{ext}'):
                if self._should_exclude(file_path, exclude_paths):
                    continue

                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()

                        for secret_type, pattern in self.CREDENTIAL_PATTERNS.items():
                            matches = re.finditer(pattern, content)
                            for match in matches:
                                line_num = content[:match.start()].count('\n') + 1
                                findings['code_secrets'].append({
                                    'type': secret_type,
                                    'file': str(file_path.relative_to(self.project_path)),
                                    'line': line_num,
                                    'severity': 'critical',
                                })

                except Exception as e:
                    if self.verbose:
                        print(f"Warning: Could not scan {file_path}: {e}")

        # Scan git history with TruffleHog
        if (self.project_path / '.git').exists():
            try:
                result = subprocess.run(
                    ['trufflehog', 'filesystem', '.', '--json'],
                    cwd=self.project_path,
                    capture_output=True,
                    text=True,
                    timeout=300
                )

                if result.stdout:
                    for line in result.stdout.strip().split('\n'):
                        if line:
                            secret = json.loads(line)
                            findings['git_secrets'].append({
                                'type': secret.get('DetectorName'),
                                'file': secret.get('SourceMetadata', {}).get('Data', {}).get('Filesystem', {}).get('file'),
                                'severity': 'critical',
                            })

            except Exception as e:
                if self.verbose:
                    print(f"Warning: Git secrets scan failed: {e}")

        return findings

    def _scan_web_app(self) -> Dict[str, Any]:
        """Scan web application security configuration."""
        findings = {
            'security_headers': [],
            'cors_config': [],
            'cookie_security': [],
        }

        # This would require a running application
        # For now, scan configuration files for common issues

        # Check Next.js config
        next_config = self.project_path / 'next.config.js'
        if next_config.exists():
            findings['security_headers'] = self._check_next_security(next_config)

        # Check Express/NestJS security middleware
        findings['cors_config'] = self._check_cors_config()

        return findings

    def _check_next_security(self, config_file: Path) -> List[Dict[str, Any]]:
        """Check Next.js security headers."""
        issues = []

        try:
            with open(config_file) as f:
                content = f.read()

                # Check for security headers
                security_headers = [
                    'X-Frame-Options',
                    'X-Content-Type-Options',
                    'X-XSS-Protection',
                    'Strict-Transport-Security',
                    'Content-Security-Policy',
                ]

                for header in security_headers:
                    if header not in content:
                        issues.append({
                            'header': header,
                            'description': f'Missing {header} security header',
                            'severity': 'medium',
                        })

        except Exception as e:
            if self.verbose:
                print(f"Warning: Could not check Next.js security: {e}")

        return issues

    def _check_cors_config(self) -> List[Dict[str, Any]]:
        """Check CORS configuration."""
        issues = []

        # Check for overly permissive CORS
        for file_path in self.project_path.rglob('*.ts'):
            try:
                with open(file_path) as f:
                    content = f.read()

                    if "cors({ origin: '*' })" in content or 'origin: "*"' in content:
                        issues.append({
                            'file': str(file_path.relative_to(self.project_path)),
                            'issue': 'overly_permissive_cors',
                            'description': 'CORS configured to allow all origins',
                            'severity': 'high',
                        })

            except:
                pass

        return issues

    def _should_exclude(self, file_path: Path, exclude_paths: List[str]) -> bool:
        """Check if file should be excluded from scanning."""
        # Default exclusions
        default_excludes = [
            'node_modules',
            '.git',
            'dist',
            'build',
            '.next',
            'coverage',
            '__pycache__',
        ]

        all_excludes = default_excludes + exclude_paths

        for exclude in all_excludes:
            if exclude in str(file_path):
                return True

        return False

    def _get_owasp_severity(self, vuln_type: str) -> str:
        """Get severity for OWASP vulnerability type."""
        severity_map = {
            'sql_injection': 'critical',
            'xss': 'high',
            'command_injection': 'critical',
            'path_traversal': 'high',
            'insecure_deserialization': 'critical',
        }
        return severity_map.get(vuln_type, 'medium')

    def _get_owasp_description(self, vuln_type: str) -> str:
        """Get description for OWASP vulnerability type."""
        descriptions = {
            'sql_injection': 'SQL injection vulnerability detected',
            'xss': 'Cross-Site Scripting (XSS) vulnerability detected',
            'command_injection': 'Command injection vulnerability detected',
            'path_traversal': 'Path traversal vulnerability detected',
            'insecure_deserialization': 'Insecure deserialization detected',
        }
        return descriptions.get(vuln_type, 'Security vulnerability detected')

    def _calculate_summary(self, findings: Dict[str, Any], severity_filter: List[str]) -> Dict[str, Any]:
        """Calculate summary of findings."""
        summary = {
            'total_findings': 0,
            'by_severity': {sev: 0 for sev in self.SEVERITY_LEVELS},
            'by_type': {},
        }

        for scan_type, scan_findings in findings.items():
            if isinstance(scan_findings, dict):
                # Handle nested findings
                for sub_type, sub_findings in scan_findings.items():
                    if isinstance(sub_findings, list):
                        for finding in sub_findings:
                            severity = finding.get('severity', 'low')
                            if severity in severity_filter:
                                summary['total_findings'] += 1
                                if severity in summary['by_severity']:
                                    summary['by_severity'][severity] += 1

                                if scan_type not in summary['by_type']:
                                    summary['by_type'][scan_type] = 0
                                summary['by_type'][scan_type] += 1

            elif isinstance(scan_findings, list):
                for finding in scan_findings:
                    severity = finding.get('severity', 'low')
                    if severity in severity_filter:
                        summary['total_findings'] += 1
                        if severity in summary['by_severity']:
                            summary['by_severity'][severity] += 1

                        if scan_type not in summary['by_type']:
                            summary['by_type'][scan_type] = 0
                        summary['by_type'][scan_type] += 1

        return summary

    def _generate_recommendations(self, findings: Dict[str, Any]) -> List[str]:
        """Generate remediation recommendations."""
        recommendations = []

        # Check for critical/high severity issues
        has_critical = False
        has_high = False

        for scan_type, scan_findings in findings.items():
            if isinstance(scan_findings, dict):
                for sub_findings in scan_findings.values():
                    if isinstance(sub_findings, list):
                        for finding in sub_findings:
                            if finding.get('severity') == 'critical':
                                has_critical = True
                            elif finding.get('severity') == 'high':
                                has_high = True

        if has_critical:
            recommendations.append("URGENT: Critical vulnerabilities detected - immediate remediation required")

        if has_high:
            recommendations.append("High severity vulnerabilities detected - prioritize remediation within 7 days")

        # Specific recommendations
        if findings.get('dependencies'):
            recommendations.append("Update vulnerable dependencies to latest secure versions")

        if findings.get('secrets'):
            recommendations.append("Rotate exposed secrets and credentials immediately")

        if findings.get('containers'):
            recommendations.append("Update base images and rebuild containers")

        return recommendations

    def save_report(self, output_file: str, results: Dict[str, Any]) -> None:
        """Save scan results to file."""
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2)

        if self.verbose:
            print(f"Report saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Comprehensive security scanner for applications and infrastructure'
    )
    parser.add_argument(
        'project_path',
        help='Path to the project directory'
    )
    parser.add_argument(
        '--scan-type',
        nargs='+',
        choices=SecurityScanner.SCAN_TYPES,
        default=['all'],
        help='Types of scans to perform'
    )
    parser.add_argument(
        '--severity',
        nargs='+',
        choices=SecurityScanner.SEVERITY_LEVELS,
        default=SecurityScanner.SEVERITY_LEVELS,
        help='Filter by severity levels'
    )
    parser.add_argument(
        '--exclude',
        nargs='+',
        default=[],
        help='Paths to exclude from scanning'
    )
    parser.add_argument(
        '--context-file',
        help='Path to context JSON file from orchestrator'
    )
    parser.add_argument(
        '--output',
        help='Output file for scan results'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose output'
    )

    args = parser.parse_args()

    scanner = SecurityScanner(
        args.project_path,
        context_file=args.context_file,
        verbose=args.verbose
    )

    results = scanner.scan(
        scan_types=args.scan_type,
        severity=args.severity,
        exclude_paths=args.exclude
    )

    if args.output:
        scanner.save_report(args.output, results)

    # Print summary
    print("\n" + "=" * 64)
    print("SECURITY SCAN RESULTS")
    print("=" * 64)
    print(f"Total findings: {results['summary']['total_findings']}")
    print(f"\nBy severity:")
    for severity in ['critical', 'high', 'medium', 'low']:
        count = results['summary']['by_severity'].get(severity, 0)
        if count > 0:
            print(f"  {severity.capitalize()}: {count}")

    if results.get('recommendations'):
        print(f"\n💡 Recommendations:")
        for rec in results['recommendations']:
            print(f"   - {rec}")

    print("=" * 64)

    # Exit with error code if critical/high findings
    if results['summary']['by_severity']['critical'] > 0 or results['summary']['by_severity']['high'] > 0:
        exit(1)


if __name__ == '__main__':
    main()
