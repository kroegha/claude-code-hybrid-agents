#!/usr/bin/env python3
"""
Quality Analyzer for Engineering Team - Senior QA
Analyzes code quality, coverage, performance, accessibility, and security.
"""

import os
import json
import argparse
import subprocess
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import re


class QualityAnalyzer:
    """Analyze project quality across multiple dimensions."""

    # Quality thresholds
    COVERAGE_TARGETS = {
        'statements': 80,
        'branches': 75,
        'functions': 80,
        'lines': 80,
    }

    PERFORMANCE_THRESHOLDS = {
        'lcp': 2.5,  # Largest Contentful Paint (seconds)
        'fid': 100,  # First Input Delay (milliseconds)
        'cls': 0.1,  # Cumulative Layout Shift
        'fcp': 1.8,  # First Contentful Paint (seconds)
        'ttfb': 600,  # Time to First Byte (milliseconds)
        'tti': 3.8,  # Time to Interactive (seconds)
    }

    ACCESSIBILITY_LEVELS = {
        'wcag-a': 0,
        'wcag-aa': 0,
        'wcag-aaa': 0,
    }

    SECURITY_SEVERITY = {
        'critical': 0,
        'high': 0,
        'medium': 5,
        'low': 10,
    }

    CODE_QUALITY_THRESHOLDS = {
        'complexity': 10,  # Maximum cyclomatic complexity
        'duplicated_lines': 3,  # Percentage of duplicated lines
        'maintainability_index': 65,  # Minimum maintainability index
        'eslint_errors': 0,
        'eslint_warnings': 10,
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

        self.frontend_path = self._detect_frontend_path()
        self.backend_path = self._detect_backend_path()

    def _load_context(self, context_file: str) -> Dict[str, Any]:
        """Load context from orchestrator or previous skills."""
        try:
            with open(context_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            if self.verbose:
                print(f"Warning: Could not load context file: {e}")
            return {}

    def _detect_frontend_path(self) -> Optional[Path]:
        """Detect frontend application path."""
        candidates = [
            self.project_path / 'apps' / 'frontend',
            self.project_path / 'apps' / 'web',
            self.project_path / 'frontend',
            self.project_path / 'web',
            self.project_path / 'client',
        ]

        for candidate in candidates:
            if candidate.exists() and (candidate / 'package.json').exists():
                return candidate

        # Check if project root is the frontend
        if (self.project_path / 'package.json').exists():
            try:
                with open(self.project_path / 'package.json') as f:
                    pkg = json.load(f)
                    if 'next' in pkg.get('dependencies', {}) or 'react' in pkg.get('dependencies', {}):
                        return self.project_path
            except:
                pass

        return None

    def _detect_backend_path(self) -> Optional[Path]:
        """Detect backend application path."""
        candidates = [
            self.project_path / 'apps' / 'backend',
            self.project_path / 'apps' / 'api',
            self.project_path / 'backend',
            self.project_path / 'api',
            self.project_path / 'server',
        ]

        for candidate in candidates:
            if candidate.exists():
                return candidate

        return None

    def analyze_all(
        self,
        coverage: bool = True,
        performance: bool = True,
        accessibility: bool = True,
        security: bool = True,
        code_quality: bool = True
    ) -> Dict[str, Any]:
        """
        Perform comprehensive quality analysis.

        Returns:
            Dictionary with analysis results across all dimensions
        """
        results = {
            'timestamp': datetime.now().isoformat(),
            'project_path': str(self.project_path),
            'analysis': {}
        }

        if coverage:
            if self.verbose:
                print("Analyzing test coverage...")
            results['analysis']['coverage'] = self.analyze_coverage()

        if code_quality:
            if self.verbose:
                print("Analyzing code quality...")
            results['analysis']['code_quality'] = self.analyze_code_quality()

        if performance:
            if self.verbose:
                print("Analyzing performance...")
            results['analysis']['performance'] = self.analyze_performance()

        if accessibility:
            if self.verbose:
                print("Analyzing accessibility...")
            results['analysis']['accessibility'] = self.analyze_accessibility()

        if security:
            if self.verbose:
                print("Analyzing security...")
            results['analysis']['security'] = self.analyze_security()

        # Calculate overall quality score
        results['overall_score'] = self._calculate_overall_score(results['analysis'])
        results['recommendations'] = self._generate_recommendations(results['analysis'])

        return results

    def analyze_coverage(self) -> Dict[str, Any]:
        """Analyze test coverage."""
        coverage_data = {
            'frontend': None,
            'backend': None,
            'overall': None,
        }

        # Analyze frontend coverage
        if self.frontend_path:
            coverage_data['frontend'] = self._analyze_frontend_coverage()

        # Analyze backend coverage
        if self.backend_path:
            coverage_data['backend'] = self._analyze_backend_coverage()

        # Calculate overall coverage
        if coverage_data['frontend'] or coverage_data['backend']:
            coverage_data['overall'] = self._calculate_overall_coverage(coverage_data)

        # Check against thresholds
        coverage_data['meets_thresholds'] = self._check_coverage_thresholds(
            coverage_data.get('overall', {})
        )

        return coverage_data

    def _analyze_frontend_coverage(self) -> Optional[Dict[str, Any]]:
        """Analyze frontend test coverage."""
        coverage_file = self.frontend_path / 'coverage' / 'coverage-summary.json'

        if not coverage_file.exists():
            # Try to run tests to generate coverage
            try:
                result = subprocess.run(
                    ['npm', 'run', 'test:coverage'],
                    cwd=self.frontend_path,
                    capture_output=True,
                    text=True,
                    timeout=300
                )

                if result.returncode != 0 and self.verbose:
                    print(f"Warning: Coverage generation failed: {result.stderr}")
            except Exception as e:
                if self.verbose:
                    print(f"Warning: Could not run coverage: {e}")
                return None

        if coverage_file.exists():
            try:
                with open(coverage_file) as f:
                    coverage_json = json.load(f)
                    total = coverage_json.get('total', {})

                    return {
                        'statements': total.get('statements', {}).get('pct', 0),
                        'branches': total.get('branches', {}).get('pct', 0),
                        'functions': total.get('functions', {}).get('pct', 0),
                        'lines': total.get('lines', {}).get('pct', 0),
                    }
            except Exception as e:
                if self.verbose:
                    print(f"Warning: Could not parse coverage file: {e}")

        return None

    def _analyze_backend_coverage(self) -> Optional[Dict[str, Any]]:
        """Analyze backend test coverage."""
        # Check for Python or Node.js backend
        if (self.backend_path / 'package.json').exists():
            return self._analyze_node_backend_coverage()
        elif (self.backend_path / 'pyproject.toml').exists() or (self.backend_path / 'setup.py').exists():
            return self._analyze_python_backend_coverage()

        return None

    def _analyze_node_backend_coverage(self) -> Optional[Dict[str, Any]]:
        """Analyze Node.js backend coverage."""
        coverage_file = self.backend_path / 'coverage' / 'coverage-summary.json'

        if coverage_file.exists():
            try:
                with open(coverage_file) as f:
                    coverage_json = json.load(f)
                    total = coverage_json.get('total', {})

                    return {
                        'statements': total.get('statements', {}).get('pct', 0),
                        'branches': total.get('branches', {}).get('pct', 0),
                        'functions': total.get('functions', {}).get('pct', 0),
                        'lines': total.get('lines', {}).get('pct', 0),
                    }
            except Exception as e:
                if self.verbose:
                    print(f"Warning: Could not parse coverage file: {e}")

        return None

    def _analyze_python_backend_coverage(self) -> Optional[Dict[str, Any]]:
        """Analyze Python backend coverage."""
        coverage_file = self.backend_path / 'coverage.json'

        if coverage_file.exists():
            try:
                with open(coverage_file) as f:
                    coverage_json = json.load(f)
                    totals = coverage_json.get('totals', {})

                    return {
                        'statements': totals.get('percent_covered', 0),
                        'branches': totals.get('percent_covered_display', 0),
                        'functions': totals.get('percent_covered', 0),
                        'lines': totals.get('percent_covered', 0),
                    }
            except Exception as e:
                if self.verbose:
                    print(f"Warning: Could not parse coverage file: {e}")

        return None

    def _calculate_overall_coverage(self, coverage_data: Dict[str, Any]) -> Dict[str, float]:
        """Calculate overall coverage from frontend and backend."""
        frontend = coverage_data.get('frontend')
        backend = coverage_data.get('backend')

        if not frontend and not backend:
            return {}

        if frontend and not backend:
            return frontend

        if backend and not frontend:
            return backend

        # Average frontend and backend coverage
        return {
            'statements': (frontend['statements'] + backend['statements']) / 2,
            'branches': (frontend['branches'] + backend['branches']) / 2,
            'functions': (frontend['functions'] + backend['functions']) / 2,
            'lines': (frontend['lines'] + backend['lines']) / 2,
        }

    def _check_coverage_thresholds(self, coverage: Dict[str, float]) -> bool:
        """Check if coverage meets thresholds."""
        if not coverage:
            return False

        for metric, threshold in self.COVERAGE_TARGETS.items():
            if coverage.get(metric, 0) < threshold:
                return False

        return True

    def analyze_code_quality(self) -> Dict[str, Any]:
        """Analyze code quality using linters and static analysis."""
        quality_data = {
            'frontend': None,
            'backend': None,
        }

        # Analyze frontend quality
        if self.frontend_path:
            quality_data['frontend'] = self._analyze_frontend_quality()

        # Analyze backend quality
        if self.backend_path:
            quality_data['backend'] = self._analyze_backend_quality()

        # Check against thresholds
        quality_data['meets_thresholds'] = self._check_quality_thresholds(quality_data)

        return quality_data

    def _analyze_frontend_quality(self) -> Dict[str, Any]:
        """Analyze frontend code quality with ESLint."""
        results = {
            'eslint': None,
            'typescript': None,
        }

        # Run ESLint
        try:
            result = subprocess.run(
                ['npx', 'eslint', '.', '--format', 'json'],
                cwd=self.frontend_path,
                capture_output=True,
                text=True,
                timeout=120
            )

            if result.stdout:
                eslint_results = json.loads(result.stdout)
                errors = sum(file.get('errorCount', 0) for file in eslint_results)
                warnings = sum(file.get('warningCount', 0) for file in eslint_results)

                results['eslint'] = {
                    'errors': errors,
                    'warnings': warnings,
                    'files_analyzed': len(eslint_results),
                }
        except Exception as e:
            if self.verbose:
                print(f"Warning: ESLint analysis failed: {e}")

        # Run TypeScript compiler
        try:
            result = subprocess.run(
                ['npx', 'tsc', '--noEmit'],
                cwd=self.frontend_path,
                capture_output=True,
                text=True,
                timeout=120
            )

            type_errors = len(result.stderr.splitlines()) if result.returncode != 0 else 0

            results['typescript'] = {
                'errors': type_errors,
                'success': result.returncode == 0,
            }
        except Exception as e:
            if self.verbose:
                print(f"Warning: TypeScript check failed: {e}")

        return results

    def _analyze_backend_quality(self) -> Dict[str, Any]:
        """Analyze backend code quality."""
        # Check for Python or Node.js backend
        if (self.backend_path / 'package.json').exists():
            return self._analyze_node_backend_quality()
        elif (self.backend_path / 'pyproject.toml').exists() or (self.backend_path / 'setup.py').exists():
            return self._analyze_python_backend_quality()

        return {}

    def _analyze_node_backend_quality(self) -> Dict[str, Any]:
        """Analyze Node.js backend quality."""
        results = {
            'eslint': None,
            'typescript': None,
        }

        # Run ESLint
        try:
            result = subprocess.run(
                ['npx', 'eslint', '.', '--format', 'json'],
                cwd=self.backend_path,
                capture_output=True,
                text=True,
                timeout=120
            )

            if result.stdout:
                eslint_results = json.loads(result.stdout)
                errors = sum(file.get('errorCount', 0) for file in eslint_results)
                warnings = sum(file.get('warningCount', 0) for file in eslint_results)

                results['eslint'] = {
                    'errors': errors,
                    'warnings': warnings,
                    'files_analyzed': len(eslint_results),
                }
        except Exception as e:
            if self.verbose:
                print(f"Warning: ESLint analysis failed: {e}")

        return results

    def _analyze_python_backend_quality(self) -> Dict[str, Any]:
        """Analyze Python backend quality."""
        results = {
            'pylint': None,
            'mypy': None,
        }

        # Run pylint
        try:
            result = subprocess.run(
                ['pylint', '--output-format=json', '.'],
                cwd=self.backend_path,
                capture_output=True,
                text=True,
                timeout=120
            )

            if result.stdout:
                pylint_results = json.loads(result.stdout)
                errors = sum(1 for item in pylint_results if item.get('type') == 'error')
                warnings = sum(1 for item in pylint_results if item.get('type') == 'warning')

                results['pylint'] = {
                    'errors': errors,
                    'warnings': warnings,
                    'issues': len(pylint_results),
                }
        except Exception as e:
            if self.verbose:
                print(f"Warning: Pylint analysis failed: {e}")

        return results

    def _check_quality_thresholds(self, quality_data: Dict[str, Any]) -> bool:
        """Check if code quality meets thresholds."""
        frontend = quality_data.get('frontend', {})
        backend = quality_data.get('backend', {})

        # Check frontend
        if frontend:
            eslint = frontend.get('eslint', {})
            if eslint.get('errors', 0) > self.CODE_QUALITY_THRESHOLDS['eslint_errors']:
                return False
            if eslint.get('warnings', 0) > self.CODE_QUALITY_THRESHOLDS['eslint_warnings']:
                return False

        # Check backend
        if backend:
            eslint = backend.get('eslint', {})
            pylint = backend.get('pylint', {})

            if eslint and eslint.get('errors', 0) > self.CODE_QUALITY_THRESHOLDS['eslint_errors']:
                return False

            if pylint and pylint.get('errors', 0) > 0:
                return False

        return True

    def analyze_performance(self) -> Dict[str, Any]:
        """Analyze frontend performance using Lighthouse."""
        performance_data = {
            'lighthouse': None,
            'bundle_size': None,
        }

        if not self.frontend_path:
            return performance_data

        # Analyze bundle size
        performance_data['bundle_size'] = self._analyze_bundle_size()

        # Run Lighthouse (if available)
        performance_data['lighthouse'] = self._run_lighthouse()

        # Check against thresholds
        performance_data['meets_thresholds'] = self._check_performance_thresholds(performance_data)

        return performance_data

    def _analyze_bundle_size(self) -> Optional[Dict[str, Any]]:
        """Analyze bundle size from build output."""
        build_dir = self.frontend_path / '.next' / 'static'

        if not build_dir.exists():
            return None

        total_size = 0
        file_count = 0

        for file_path in build_dir.rglob('*'):
            if file_path.is_file():
                total_size += file_path.stat().st_size
                file_count += 1

        return {
            'total_size_kb': round(total_size / 1024, 2),
            'file_count': file_count,
        }

    def _run_lighthouse(self) -> Optional[Dict[str, Any]]:
        """Run Lighthouse performance audit."""
        try:
            # Check if lighthouse is available
            result = subprocess.run(
                ['npx', 'lighthouse', '--version'],
                capture_output=True,
                timeout=10
            )

            if result.returncode != 0:
                return None

            # Run lighthouse (requires running dev server)
            result = subprocess.run(
                [
                    'npx', 'lighthouse',
                    'http://localhost:3000',
                    '--output=json',
                    '--output-path=lighthouse-report.json',
                    '--chrome-flags="--headless"',
                    '--quiet'
                ],
                cwd=self.frontend_path,
                capture_output=True,
                timeout=120
            )

            report_file = self.frontend_path / 'lighthouse-report.json'
            if report_file.exists():
                with open(report_file) as f:
                    report = json.load(f)
                    audits = report.get('audits', {})

                    return {
                        'performance_score': report.get('categories', {}).get('performance', {}).get('score', 0) * 100,
                        'fcp': audits.get('first-contentful-paint', {}).get('numericValue', 0) / 1000,
                        'lcp': audits.get('largest-contentful-paint', {}).get('numericValue', 0) / 1000,
                        'tti': audits.get('interactive', {}).get('numericValue', 0) / 1000,
                        'cls': audits.get('cumulative-layout-shift', {}).get('numericValue', 0),
                    }
        except Exception as e:
            if self.verbose:
                print(f"Warning: Lighthouse analysis failed: {e}")

        return None

    def _check_performance_thresholds(self, performance_data: Dict[str, Any]) -> bool:
        """Check if performance meets thresholds."""
        lighthouse = performance_data.get('lighthouse')

        if not lighthouse:
            return True  # Can't check if no data

        for metric, threshold in self.PERFORMANCE_THRESHOLDS.items():
            value = lighthouse.get(metric)
            if value is not None and value > threshold:
                return False

        return True

    def analyze_accessibility(self) -> Dict[str, Any]:
        """Analyze accessibility compliance."""
        accessibility_data = {
            'axe_violations': None,
            'lighthouse_score': None,
        }

        if not self.frontend_path:
            return accessibility_data

        # Run axe-core accessibility scan
        accessibility_data['axe_violations'] = self._run_axe_scan()

        # Check Lighthouse accessibility score
        lighthouse_report = self.frontend_path / 'lighthouse-report.json'
        if lighthouse_report.exists():
            try:
                with open(lighthouse_report) as f:
                    report = json.load(f)
                    accessibility_data['lighthouse_score'] = report.get('categories', {}).get('accessibility', {}).get('score', 0) * 100
            except:
                pass

        # Check against thresholds
        accessibility_data['meets_thresholds'] = self._check_accessibility_thresholds(accessibility_data)

        return accessibility_data

    def _run_axe_scan(self) -> Optional[Dict[str, Any]]:
        """Run axe-core accessibility scan."""
        # This would require a running instance and Playwright
        # For now, return placeholder structure
        return {
            'violations': [],
            'passes': [],
            'incomplete': [],
        }

    def _check_accessibility_thresholds(self, accessibility_data: Dict[str, Any]) -> bool:
        """Check if accessibility meets thresholds."""
        violations = accessibility_data.get('axe_violations', {})

        if violations and violations.get('violations'):
            # Check for critical violations
            critical_violations = [
                v for v in violations['violations']
                if v.get('impact') in ['critical', 'serious']
            ]
            if critical_violations:
                return False

        lighthouse_score = accessibility_data.get('lighthouse_score', 100)
        if lighthouse_score < 90:
            return False

        return True

    def analyze_security(self) -> Dict[str, Any]:
        """Analyze security vulnerabilities."""
        security_data = {
            'npm_audit': None,
            'dependencies': None,
        }

        # Run npm audit for frontend
        if self.frontend_path and (self.frontend_path / 'package.json').exists():
            security_data['npm_audit'] = self._run_npm_audit(self.frontend_path)

        # Run npm audit for backend
        if self.backend_path and (self.backend_path / 'package.json').exists():
            security_data['backend_audit'] = self._run_npm_audit(self.backend_path)

        # Check against thresholds
        security_data['meets_thresholds'] = self._check_security_thresholds(security_data)

        return security_data

    def _run_npm_audit(self, path: Path) -> Optional[Dict[str, Any]]:
        """Run npm audit for security vulnerabilities."""
        try:
            result = subprocess.run(
                ['npm', 'audit', '--json'],
                cwd=path,
                capture_output=True,
                text=True,
                timeout=60
            )

            if result.stdout:
                audit_data = json.loads(result.stdout)

                vulnerabilities = audit_data.get('vulnerabilities', {})
                metadata = audit_data.get('metadata', {})

                severity_counts = {
                    'critical': 0,
                    'high': 0,
                    'moderate': 0,
                    'low': 0,
                }

                for vuln_name, vuln_data in vulnerabilities.items():
                    severity = vuln_data.get('severity', 'low')
                    if severity in severity_counts:
                        severity_counts[severity] += 1

                return {
                    'vulnerabilities': severity_counts,
                    'total': sum(severity_counts.values()),
                    'dependencies': metadata.get('dependencies', 0),
                }
        except Exception as e:
            if self.verbose:
                print(f"Warning: npm audit failed: {e}")

        return None

    def _check_security_thresholds(self, security_data: Dict[str, Any]) -> bool:
        """Check if security meets thresholds."""
        npm_audit = security_data.get('npm_audit', {})
        backend_audit = security_data.get('backend_audit', {})

        for audit in [npm_audit, backend_audit]:
            if not audit:
                continue

            vulnerabilities = audit.get('vulnerabilities', {})

            for severity, threshold in self.SECURITY_SEVERITY.items():
                if vulnerabilities.get(severity, 0) > threshold:
                    return False

        return True

    def _calculate_overall_score(self, analysis: Dict[str, Any]) -> float:
        """Calculate overall quality score."""
        scores = []
        weights = {
            'coverage': 0.25,
            'code_quality': 0.25,
            'performance': 0.20,
            'accessibility': 0.15,
            'security': 0.15,
        }

        # Coverage score
        coverage = analysis.get('coverage', {}).get('overall', {})
        if coverage:
            coverage_score = sum(coverage.values()) / 4
            scores.append(coverage_score * weights['coverage'])

        # Code quality score
        code_quality = analysis.get('code_quality', {})
        if code_quality.get('meets_thresholds'):
            scores.append(100 * weights['code_quality'])
        else:
            scores.append(50 * weights['code_quality'])

        # Performance score
        performance = analysis.get('performance', {})
        lighthouse = performance.get('lighthouse', {})
        if lighthouse:
            perf_score = lighthouse.get('performance_score', 0)
            scores.append(perf_score * weights['performance'])

        # Accessibility score
        accessibility = analysis.get('accessibility', {})
        a11y_score = accessibility.get('lighthouse_score', 0)
        if a11y_score:
            scores.append(a11y_score * weights['accessibility'])

        # Security score
        security = analysis.get('security', {})
        if security.get('meets_thresholds'):
            scores.append(100 * weights['security'])
        else:
            scores.append(50 * weights['security'])

        return round(sum(scores), 2) if scores else 0

    def _generate_recommendations(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on analysis results."""
        recommendations = []

        # Coverage recommendations
        coverage = analysis.get('coverage', {})
        if coverage and not coverage.get('meets_thresholds'):
            overall = coverage.get('overall', {})
            for metric, value in overall.items():
                target = self.COVERAGE_TARGETS.get(metric, 80)
                if value < target:
                    recommendations.append(
                        f"Increase {metric} coverage from {value:.1f}% to {target}%"
                    )

        # Code quality recommendations
        code_quality = analysis.get('code_quality', {})
        if code_quality and not code_quality.get('meets_thresholds'):
            frontend = code_quality.get('frontend', {})
            eslint = frontend.get('eslint', {})

            if eslint.get('errors', 0) > 0:
                recommendations.append(f"Fix {eslint['errors']} ESLint errors")

            if eslint.get('warnings', 0) > 10:
                recommendations.append(f"Address {eslint['warnings']} ESLint warnings")

        # Performance recommendations
        performance = analysis.get('performance', {})
        if performance and not performance.get('meets_thresholds'):
            lighthouse = performance.get('lighthouse', {})

            if lighthouse:
                if lighthouse.get('lcp', 0) > self.PERFORMANCE_THRESHOLDS['lcp']:
                    recommendations.append("Optimize Largest Contentful Paint (LCP)")

                if lighthouse.get('cls', 0) > self.PERFORMANCE_THRESHOLDS['cls']:
                    recommendations.append("Reduce Cumulative Layout Shift (CLS)")

        # Accessibility recommendations
        accessibility = analysis.get('accessibility', {})
        if accessibility and not accessibility.get('meets_thresholds'):
            recommendations.append("Address accessibility violations")
            recommendations.append("Improve WCAG compliance")

        # Security recommendations
        security = analysis.get('security', {})
        if security and not security.get('meets_thresholds'):
            npm_audit = security.get('npm_audit', {})
            vulnerabilities = npm_audit.get('vulnerabilities', {})

            if vulnerabilities.get('critical', 0) > 0:
                recommendations.append(f"Fix {vulnerabilities['critical']} critical vulnerabilities")

            if vulnerabilities.get('high', 0) > 0:
                recommendations.append(f"Fix {vulnerabilities['high']} high severity vulnerabilities")

        return recommendations

    def save_report(self, output_file: str, results: Dict[str, Any]) -> None:
        """Save analysis report to file."""
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2)

        if self.verbose:
            print(f"Report saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Analyze project quality across multiple dimensions'
    )
    parser.add_argument(
        'project_path',
        help='Path to the project directory'
    )
    parser.add_argument(
        '--no-coverage',
        action='store_true',
        help='Skip coverage analysis'
    )
    parser.add_argument(
        '--no-performance',
        action='store_true',
        help='Skip performance analysis'
    )
    parser.add_argument(
        '--no-accessibility',
        action='store_true',
        help='Skip accessibility analysis'
    )
    parser.add_argument(
        '--no-security',
        action='store_true',
        help='Skip security analysis'
    )
    parser.add_argument(
        '--no-code-quality',
        action='store_true',
        help='Skip code quality analysis'
    )
    parser.add_argument(
        '--context-file',
        help='Path to context JSON file from orchestrator'
    )
    parser.add_argument(
        '--output',
        help='Output file for quality report'
    )
    parser.add_argument(
        '--json',
        action='store_true',
        help='Output results as JSON'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose output'
    )

    args = parser.parse_args()

    analyzer = QualityAnalyzer(
        args.project_path,
        context_file=args.context_file,
        verbose=args.verbose
    )

    results = analyzer.analyze_all(
        coverage=not args.no_coverage,
        performance=not args.no_performance,
        accessibility=not args.no_accessibility,
        security=not args.no_security,
        code_quality=not args.no_code_quality
    )

    if args.output:
        analyzer.save_report(args.output, results)

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print("\n" + "=" * 64)
        print("QUALITY ANALYSIS REPORT")
        print("=" * 64)
        print(f"Overall Score: {results.get('overall_score', 0):.1f}/100")
        print("\n📊 Analysis Results:")

        analysis = results.get('analysis', {})

        # Coverage
        coverage = analysis.get('coverage', {})
        if coverage:
            overall = coverage.get('overall', {})
            print(f"\n  Coverage:")
            print(f"    Lines: {overall.get('lines', 0):.1f}%")
            print(f"    Branches: {overall.get('branches', 0):.1f}%")
            print(f"    Functions: {overall.get('functions', 0):.1f}%")
            print(f"    Status: {'✅ Pass' if coverage.get('meets_thresholds') else '❌ Fail'}")

        # Code Quality
        code_quality = analysis.get('code_quality', {})
        if code_quality:
            print(f"\n  Code Quality:")
            print(f"    Status: {'✅ Pass' if code_quality.get('meets_thresholds') else '❌ Fail'}")

        # Performance
        performance = analysis.get('performance', {})
        if performance:
            lighthouse = performance.get('lighthouse', {})
            if lighthouse:
                print(f"\n  Performance:")
                print(f"    Score: {lighthouse.get('performance_score', 0):.1f}")
                print(f"    LCP: {lighthouse.get('lcp', 0):.2f}s")
                print(f"    FCP: {lighthouse.get('fcp', 0):.2f}s")
                print(f"    Status: {'✅ Pass' if performance.get('meets_thresholds') else '❌ Fail'}")

        # Accessibility
        accessibility = analysis.get('accessibility', {})
        if accessibility:
            print(f"\n  Accessibility:")
            print(f"    Score: {accessibility.get('lighthouse_score', 0):.1f}")
            print(f"    Status: {'✅ Pass' if accessibility.get('meets_thresholds') else '❌ Fail'}")

        # Security
        security = analysis.get('security', {})
        if security:
            npm_audit = security.get('npm_audit', {})
            if npm_audit:
                vulnerabilities = npm_audit.get('vulnerabilities', {})
                print(f"\n  Security:")
                print(f"    Critical: {vulnerabilities.get('critical', 0)}")
                print(f"    High: {vulnerabilities.get('high', 0)}")
                print(f"    Medium: {vulnerabilities.get('moderate', 0)}")
                print(f"    Status: {'✅ Pass' if security.get('meets_thresholds') else '❌ Fail'}")

        # Recommendations
        recommendations = results.get('recommendations', [])
        if recommendations:
            print(f"\n💡 Recommendations:")
            for rec in recommendations:
                print(f"   - {rec}")

        print("=" * 64)


if __name__ == '__main__':
    main()
