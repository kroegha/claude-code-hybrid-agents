#!/usr/bin/env python3
"""
Test Strategy Generator for Quality Assurance

Generates comprehensive test strategies with test pyramid, coverage targets, risk assessment,
and quality gates aligned with project requirements.

Usage:
    python test_strategy_generator.py <project-path> --analyze
    python test_strategy_generator.py <project-path> --feature users --risk-level high
    python test_strategy_generator.py <project-path> --coverage-target 80
    python test_strategy_generator.py <project-path> --accessibility wcag-aa
    python test_strategy_generator.py <project-path> --context-file .claude/engineering-context.json --json

For Claude Code integration, this script coordinates with:
- Read tool: Analyze existing codebase and requirements
- Write tool: Generate test strategy documentation
- Glob tool: Find components and modules to test
- Grep tool: Identify high-risk areas and complexity
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any


class TestStrategyGenerator:
    """Generate comprehensive test strategies and quality plans."""

    FRAMEWORK_VERSIONS = {
        'playwright': '1.40.0',
        'vitest': '1.0.0',
        'jest': '29.7.0',
        'testing-library': '14.1.0',
        'supertest': '6.3.0',
    }

    RISK_LEVELS = {
        'critical': 'Business-critical features requiring extensive testing',
        'high': 'Important features with significant business impact',
        'medium': 'Standard features with moderate impact',
        'low': 'Minor features or low-risk areas',
    }

    COVERAGE_TARGETS = {
        'unit': 80,          # Unit test coverage target
        'integration': 70,   # Integration test coverage target
        'e2e': 'critical',   # E2E test coverage (critical paths)
    }

    def __init__(
        self,
        project_path: str,
        context_file: Optional[str] = None,
        fetch_latest: bool = False,
        verbose: bool = False
    ):
        self.project_path = Path(project_path).resolve()
        self.context_file = context_file
        self.fetch_latest = fetch_latest
        self.verbose = verbose
        self.context = self._load_context()
        self.versions = self._get_framework_versions()

    def _load_context(self) -> Dict:
        """Load context from orchestrator if available."""
        if self.context_file and os.path.exists(self.context_file):
            with open(self.context_file, 'r') as f:
                return json.load(f)
        return {}

    def _get_framework_versions(self) -> Dict[str, str]:
        """Get framework versions (with Context7 integration in production)."""
        versions = self.FRAMEWORK_VERSIONS.copy()

        if self.fetch_latest:
            # In production: Query Context7 MCP server for latest versions
            # versions['playwright'] = context7.get_library_docs('/microsoft/playwright')
            if self.verbose:
                print("ℹ️  Context7 integration: Would fetch latest versions here")

        return versions

    def analyze_project(self) -> Dict[str, Any]:
        """Analyze project to understand testing requirements."""
        if self.verbose:
            print("🔍 Analyzing project structure and requirements...")

        analysis = {
            'frontend': self._analyze_frontend(),
            'backend': self._analyze_backend(),
            'complexity': self._assess_complexity(),
            'risk_areas': self._identify_risk_areas(),
        }

        return analysis

    def _analyze_frontend(self) -> Dict:
        """Analyze frontend structure and components."""
        frontend_dirs = [
            self.project_path / 'src',
            self.project_path / 'apps' / 'frontend' / 'src',
        ]

        components = []
        for frontend_dir in frontend_dirs:
            if frontend_dir.exists():
                # Simulated component discovery
                components = [
                    {'name': 'UserList', 'path': 'src/components/UserList.tsx', 'complexity': 'medium'},
                    {'name': 'UserForm', 'path': 'src/components/UserForm.tsx', 'complexity': 'high'},
                    {'name': 'Dashboard', 'path': 'src/app/dashboard/page.tsx', 'complexity': 'medium'},
                ]
                break

        return {
            'exists': bool(components),
            'components': components,
            'total_components': len(components),
            'framework': 'nextjs' if any(d.exists() for d in frontend_dirs) else None
        }

    def _analyze_backend(self) -> Dict:
        """Analyze backend structure and endpoints."""
        backend_dirs = [
            self.project_path / 'apps' / 'backend' / 'src',
            self.project_path / 'src' / 'api',
        ]

        endpoints = []
        for backend_dir in backend_dirs:
            if backend_dir.exists():
                # Simulated endpoint discovery
                endpoints = [
                    {'path': '/api/users', 'method': 'GET', 'auth': True, 'risk': 'medium'},
                    {'path': '/api/users', 'method': 'POST', 'auth': True, 'risk': 'high'},
                    {'path': '/api/auth/login', 'method': 'POST', 'auth': False, 'risk': 'critical'},
                ]
                break

        return {
            'exists': bool(endpoints),
            'endpoints': endpoints,
            'total_endpoints': len(endpoints),
            'framework': 'nestjs' if any(d.exists() for d in backend_dirs) else None
        }

    def _assess_complexity(self) -> Dict:
        """Assess overall project complexity."""
        # Simulated complexity assessment
        return {
            'overall': 'medium',
            'frontend_complexity': 'medium',
            'backend_complexity': 'medium',
            'integration_complexity': 'high',
            'factors': [
                'Multiple user roles and permissions',
                'Real-time features',
                'Complex state management',
                'API integration with multiple services'
            ]
        }

    def _identify_risk_areas(self) -> List[Dict]:
        """Identify high-risk areas requiring extensive testing."""
        return [
            {
                'area': 'Authentication & Authorization',
                'risk_level': 'critical',
                'rationale': 'Security-critical functionality affecting all users',
                'testing_priority': 1
            },
            {
                'area': 'Payment Processing',
                'risk_level': 'critical',
                'rationale': 'Financial transactions with legal/compliance requirements',
                'testing_priority': 1
            },
            {
                'area': 'User Data Management',
                'risk_level': 'high',
                'rationale': 'CRUD operations on sensitive user data',
                'testing_priority': 2
            },
            {
                'area': 'Real-time Notifications',
                'risk_level': 'medium',
                'rationale': 'User experience feature with moderate impact',
                'testing_priority': 3
            }
        ]

    def generate_test_strategy(
        self,
        feature: Optional[str] = None,
        risk_level: str = 'medium',
        coverage_target: int = 80,
        accessibility_level: str = 'wcag-aa'
    ) -> Dict[str, Any]:
        """Generate comprehensive test strategy."""

        if self.verbose:
            print(f"📝 Generating test strategy...")
            print(f"   Feature: {feature or 'all'}")
            print(f"   Risk: {risk_level}")
            print(f"   Coverage: {coverage_target}%")

        # Analyze project
        analysis = self.analyze_project()

        # Generate strategy components
        strategy = {
            'overview': self._generate_overview(analysis, feature),
            'test_pyramid': self._generate_test_pyramid(risk_level),
            'coverage_targets': self._generate_coverage_targets(coverage_target),
            'test_scenarios': self._generate_test_scenarios(analysis, feature),
            'quality_gates': self._generate_quality_gates(coverage_target, accessibility_level),
            'automation_strategy': self._generate_automation_strategy(),
            'timeline': self._generate_timeline(analysis),
        }

        return strategy

    def _generate_overview(self, analysis: Dict, feature: Optional[str]) -> str:
        """Generate test strategy overview."""
        return f"""# Test Strategy Overview

## Scope
{f'Feature: {feature}' if feature else 'Complete application testing'}

## Project Analysis
- **Frontend**: {analysis['frontend']['total_components']} components ({analysis['frontend']['framework']})
- **Backend**: {analysis['backend']['total_endpoints']} API endpoints ({analysis['backend']['framework']})
- **Complexity**: {analysis['complexity']['overall']}

## Testing Approach
We will follow the test pyramid methodology with emphasis on:
1. Comprehensive unit testing (70% of tests)
2. Critical integration testing (20% of tests)
3. End-to-end testing of user workflows (10% of tests)

## Risk Assessment
High-risk areas identified:
{chr(10).join(f"- {area['area']} ({area['risk_level']})" for area in analysis['risk_areas'][:3])}
"""

    def _generate_test_pyramid(self, risk_level: str) -> Dict:
        """Generate test pyramid distribution."""
        # Adjust distribution based on risk level
        if risk_level == 'critical':
            return {
                'unit': {'percentage': 60, 'count_estimate': 120},
                'integration': {'percentage': 25, 'count_estimate': 50},
                'e2e': {'percentage': 15, 'count_estimate': 30},
                'rationale': 'Higher E2E coverage for critical features'
            }
        elif risk_level == 'high':
            return {
                'unit': {'percentage': 65, 'count_estimate': 130},
                'integration': {'percentage': 25, 'count_estimate': 50},
                'e2e': {'percentage': 10, 'count_estimate': 20},
                'rationale': 'Balanced coverage with focus on integration'
            }
        else:
            return {
                'unit': {'percentage': 70, 'count_estimate': 140},
                'integration': {'percentage': 20, 'count_estimate': 40},
                'e2e': {'percentage': 10, 'count_estimate': 20},
                'rationale': 'Standard test pyramid distribution'
            }

    def _generate_coverage_targets(self, target: int) -> Dict:
        """Generate coverage targets by layer."""
        return {
            'overall': target,
            'unit': target,
            'integration': max(70, target - 10),
            'e2e': 'critical_paths',
            'components': {
                'frontend_components': target,
                'backend_services': target,
                'api_endpoints': max(90, target + 10),
                'utilities': max(80, target)
            }
        }

    def _generate_test_scenarios(self, analysis: Dict, feature: Optional[str]) -> List[Dict]:
        """Generate test scenarios."""
        scenarios = []

        # Frontend scenarios
        if analysis['frontend']['exists']:
            scenarios.extend([
                {
                    'id': 'FE-001',
                    'category': 'frontend',
                    'title': 'User can view list of items',
                    'priority': 'high',
                    'test_type': 'e2e',
                    'steps': [
                        'Navigate to dashboard',
                        'Verify items are displayed',
                        'Verify pagination works',
                        'Verify sorting works'
                    ]
                },
                {
                    'id': 'FE-002',
                    'category': 'frontend',
                    'title': 'User can submit form successfully',
                    'priority': 'critical',
                    'test_type': 'e2e',
                    'steps': [
                        'Fill form with valid data',
                        'Submit form',
                        'Verify success message',
                        'Verify data is saved'
                    ]
                }
            ])

        # Backend scenarios
        if analysis['backend']['exists']:
            scenarios.extend([
                {
                    'id': 'BE-001',
                    'category': 'backend',
                    'title': 'API returns correct data for GET request',
                    'priority': 'high',
                    'test_type': 'integration',
                    'steps': [
                        'Send GET request to endpoint',
                        'Verify status code is 200',
                        'Verify response schema',
                        'Verify data integrity'
                    ]
                },
                {
                    'id': 'BE-002',
                    'category': 'backend',
                    'title': 'API validates input data correctly',
                    'priority': 'critical',
                    'test_type': 'integration',
                    'steps': [
                        'Send POST with invalid data',
                        'Verify status code is 400',
                        'Verify error message',
                        'Verify data not saved'
                    ]
                }
            ])

        return scenarios

    def _generate_quality_gates(self, coverage: int, accessibility: str) -> Dict:
        """Generate quality gate thresholds."""
        return {
            'code_coverage': {
                'threshold': coverage,
                'enforce': True,
                'fail_build': True
            },
            'test_execution': {
                'all_tests_pass': True,
                'flaky_test_tolerance': 0,
                'fail_build': True
            },
            'code_quality': {
                'eslint_errors': 0,
                'eslint_warnings_max': 10,
                'typescript_errors': 0,
                'fail_build': True
            },
            'performance': {
                'lighthouse_score': 90,
                'lcp_threshold_ms': 2500,
                'fid_threshold_ms': 100,
                'cls_threshold': 0.1,
                'fail_build': False  # Warning only
            },
            'accessibility': {
                'standard': accessibility,
                'axe_violations': 0,
                'wcag_level': 'AA',
                'fail_build': True
            },
            'security': {
                'critical_vulnerabilities': 0,
                'high_vulnerabilities': 0,
                'dependency_audit': True,
                'fail_build': True
            }
        }

    def _generate_automation_strategy(self) -> Dict:
        """Generate test automation strategy."""
        return {
            'unit_tests': {
                'framework': 'vitest',
                'execution': 'on_every_commit',
                'parallel': True,
                'timeout_ms': 5000
            },
            'integration_tests': {
                'framework': 'supertest',
                'execution': 'on_pr_and_main',
                'parallel': True,
                'timeout_ms': 30000
            },
            'e2e_tests': {
                'framework': 'playwright',
                'execution': 'on_pr_and_main',
                'parallel': True,
                'browsers': ['chrome', 'firefox'],
                'timeout_ms': 60000
            },
            'visual_regression': {
                'tool': 'playwright',
                'execution': 'on_pr',
                'baseline_update': 'manual'
            },
            'accessibility': {
                'tool': 'axe-core',
                'execution': 'on_every_commit',
                'integration': 'unit_and_e2e'
            },
            'ci_cd': {
                'platform': 'github_actions',
                'test_on_push': True,
                'test_on_pr': True,
                'quality_gates': True
            }
        }

    def _generate_timeline(self, analysis: Dict) -> Dict:
        """Generate implementation timeline."""
        component_count = analysis['frontend']['total_components']
        endpoint_count = analysis['backend']['total_endpoints']

        # Estimate effort
        unit_test_days = (component_count + endpoint_count) * 0.5
        integration_days = endpoint_count * 0.3
        e2e_days = max(3, component_count * 0.2)

        return {
            'phases': [
                {
                    'phase': 'Setup & Configuration',
                    'duration_days': 2,
                    'tasks': [
                        'Install testing frameworks',
                        'Configure test runners',
                        'Setup CI/CD pipelines',
                        'Create test utilities'
                    ]
                },
                {
                    'phase': 'Unit Testing',
                    'duration_days': int(unit_test_days),
                    'tasks': [
                        'Write component unit tests',
                        'Write service unit tests',
                        'Write utility unit tests',
                        'Achieve coverage targets'
                    ]
                },
                {
                    'phase': 'Integration Testing',
                    'duration_days': int(integration_days),
                    'tasks': [
                        'Write API integration tests',
                        'Write database integration tests',
                        'Test error scenarios',
                        'Test authentication flows'
                    ]
                },
                {
                    'phase': 'E2E Testing',
                    'duration_days': int(e2e_days),
                    'tasks': [
                        'Create page object models',
                        'Write user workflow tests',
                        'Setup visual regression',
                        'Cross-browser testing'
                    ]
                },
                {
                    'phase': 'Quality Validation',
                    'duration_days': 2,
                    'tasks': [
                        'Validate coverage targets',
                        'Review quality metrics',
                        'Fix flaky tests',
                        'Document test strategy'
                    ]
                }
            ],
            'total_days': int(unit_test_days + integration_days + e2e_days + 4)
        }

    def save_strategy(self, strategy: Dict) -> Dict[str, str]:
        """Save test strategy to documentation files."""
        strategy_dir = self.project_path / 'tests' / 'strategy'
        strategy_dir.mkdir(parents=True, exist_ok=True)

        files = {}

        # Test plan
        files['test-plan.md'] = self._generate_test_plan_doc(strategy)

        # Test pyramid
        files['test-pyramid.md'] = self._generate_pyramid_doc(strategy['test_pyramid'])

        # Risk assessment
        files['risk-assessment.md'] = self._generate_risk_doc()

        # Coverage targets
        files['coverage-targets.md'] = self._generate_coverage_doc(strategy['coverage_targets'])

        # Quality gates
        files['quality-gates.md'] = self._generate_gates_doc(strategy['quality_gates'])

        saved_files = {}
        for filename, content in files.items():
            file_path = strategy_dir / filename

            # In production: Use Claude Code Write tool
            with open(file_path, 'w') as f:
                f.write(content)

            saved_files[filename] = str(file_path)

            if self.verbose:
                print(f"✅ Created: {file_path}")

        return saved_files

    def _generate_test_plan_doc(self, strategy: Dict) -> str:
        """Generate test plan markdown document."""
        return f"""{strategy['overview']}

## Test Pyramid Distribution
- **Unit Tests**: {strategy['test_pyramid']['unit']['percentage']}% (~{strategy['test_pyramid']['unit']['count_estimate']} tests)
- **Integration Tests**: {strategy['test_pyramid']['integration']['percentage']}% (~{strategy['test_pyramid']['integration']['count_estimate']} tests)
- **E2E Tests**: {strategy['test_pyramid']['e2e']['percentage']}% (~{strategy['test_pyramid']['e2e']['count_estimate']} tests)

## Test Scenarios
{chr(10).join(f"### {s['id']}: {s['title']}" + chr(10) + f"**Priority**: {s['priority']}" + chr(10) + f"**Type**: {s['test_type']}" for s in strategy['test_scenarios'][:3])}

## Timeline
**Total Duration**: {strategy['timeline']['total_days']} days

{chr(10).join(f"### {p['phase']} ({p['duration_days']} days)" for p in strategy['timeline']['phases'])}

## Automation Strategy
- **Unit Tests**: {strategy['automation_strategy']['unit_tests']['framework']} (on every commit)
- **Integration Tests**: {strategy['automation_strategy']['integration_tests']['framework']} (on PR)
- **E2E Tests**: {strategy['automation_strategy']['e2e_tests']['framework']} (on PR)
"""

    def _generate_pyramid_doc(self, pyramid: Dict) -> str:
        """Generate test pyramid documentation."""
        return f"""# Test Pyramid Strategy

## Distribution
```
         /\\
        /  \\        E2E Tests ({pyramid['e2e']['percentage']}%)
       /____\\       ~{pyramid['e2e']['count_estimate']} tests
      /      \\
     /        \\     Integration Tests ({pyramid['integration']['percentage']}%)
    /__________\\    ~{pyramid['integration']['count_estimate']} tests
   /            \\
  /              \\  Unit Tests ({pyramid['unit']['percentage']}%)
 /________________\\ ~{pyramid['unit']['count_estimate']} tests
```

## Rationale
{pyramid['rationale']}

## Guidelines
- **Unit Tests**: Fast, isolated, comprehensive coverage
- **Integration Tests**: Test component interactions, API contracts
- **E2E Tests**: Critical user journeys, cross-browser validation
"""

    def _generate_risk_doc(self) -> str:
        """Generate risk assessment documentation."""
        return """# Risk Assessment

## High-Risk Areas
1. **Authentication & Authorization** - Security critical
2. **Payment Processing** - Financial/legal implications
3. **User Data Management** - Privacy/compliance requirements

## Testing Priorities
- Priority 1: Critical security and financial features
- Priority 2: Core business functionality
- Priority 3: User experience enhancements
"""

    def _generate_coverage_doc(self, targets: Dict) -> str:
        """Generate coverage targets documentation."""
        return f"""# Coverage Targets

## Overall Target
**{targets['overall']}%** code coverage

## By Layer
- **Unit Tests**: {targets['unit']}%
- **Integration Tests**: {targets['integration']}%
- **E2E Tests**: {targets['e2e']}

## By Component
- Frontend Components: {targets['components']['frontend_components']}%
- Backend Services: {targets['components']['backend_services']}%
- API Endpoints: {targets['components']['api_endpoints']}%
- Utilities: {targets['components']['utilities']}%
"""

    def _generate_gates_doc(self, gates: Dict) -> str:
        """Generate quality gates documentation."""
        return f"""# Quality Gates

## Code Coverage
- Minimum: {gates['code_coverage']['threshold']}%
- Fail Build: {gates['code_coverage']['fail_build']}

## Code Quality
- ESLint Errors: {gates['code_quality']['eslint_errors']}
- TypeScript Errors: {gates['code_quality']['typescript_errors']}

## Performance
- Lighthouse Score: ≥{gates['performance']['lighthouse_score']}
- LCP: ≤{gates['performance']['lcp_threshold_ms']}ms
- FID: ≤{gates['performance']['fid_threshold_ms']}ms

## Accessibility
- Standard: {gates['accessibility']['standard']}
- Axe Violations: {gates['accessibility']['axe_violations']}

## Security
- Critical Vulnerabilities: {gates['security']['critical_vulnerabilities']}
- High Vulnerabilities: {gates['security']['high_vulnerabilities']}
"""

    def update_context(self, strategy_info: Dict) -> None:
        """Update context file with test strategy information."""
        if not self.context_file:
            return

        context = self.context.copy()

        if 'qa_implementation' not in context:
            context['qa_implementation'] = {}

        context['qa_implementation']['test_strategy'] = strategy_info

        # In production: Use Claude Code Write tool
        with open(self.context_file, 'w') as f:
            json.dump(context, f, indent=2)

        if self.verbose:
            print(f"📝 Updated context: {self.context_file}")


def main():
    parser = argparse.ArgumentParser(
        description='Generate comprehensive test strategy',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate test strategy
  python test_strategy_generator.py ./my-app --analyze

  # For specific feature
  python test_strategy_generator.py ./my-app --feature users --risk-level high

  # With coverage targets
  python test_strategy_generator.py ./my-app --coverage-target 80

  # With accessibility requirements
  python test_strategy_generator.py ./my-app --accessibility wcag-aa

  # For orchestrator integration
  python test_strategy_generator.py ./my-app --context-file .claude/engineering-context.json --json
        """
    )

    parser.add_argument('project_path', help='Path to project directory')
    parser.add_argument('--analyze', action='store_true', help='Analyze project and generate strategy')
    parser.add_argument('--feature', help='Focus on specific feature')
    parser.add_argument('--risk-level', choices=list(TestStrategyGenerator.RISK_LEVELS.keys()), default='medium')
    parser.add_argument('--coverage-target', type=int, default=80, help='Coverage target percentage')
    parser.add_argument('--accessibility', choices=['wcag-a', 'wcag-aa', 'wcag-aaa'], default='wcag-aa')
    parser.add_argument('--context-file', help='Context file for orchestrator integration')
    parser.add_argument('--json', action='store_true', help='Output JSON for orchestrator')
    parser.add_argument('--verbose', action='store_true', help='Verbose output')

    args = parser.parse_args()

    generator = TestStrategyGenerator(
        project_path=args.project_path,
        context_file=args.context_file,
        verbose=args.verbose
    )

    # Generate strategy
    strategy = generator.generate_test_strategy(
        feature=args.feature,
        risk_level=args.risk_level,
        coverage_target=args.coverage_target,
        accessibility_level=args.accessibility
    )

    # Save strategy
    saved_files = generator.save_strategy(strategy)

    # Prepare strategy info
    strategy_info = {
        'approach': 'test-pyramid',
        'unit_target': strategy['coverage_targets']['unit'],
        'integration_target': strategy['coverage_targets']['integration'],
        'e2e_coverage': strategy['coverage_targets']['e2e'],
        'total_scenarios': len(strategy['test_scenarios']),
        'timeline_days': strategy['timeline']['total_days']
    }

    # Update context
    if args.context_file:
        generator.update_context(strategy_info)

    # Output results
    if args.json:
        output = {
            'status': 'success',
            'strategy': strategy_info,
            'files_created': len(saved_files)
        }
        print(json.dumps(output, indent=2))
    else:
        print("\n" + "="*64)
        print("TEST STRATEGY GENERATED")
        print("="*64)
        print(f"📋 Feature: {args.feature or 'all'}")
        print(f"🎯 Risk Level: {args.risk_level}")
        print(f"📊 Coverage Target: {args.coverage_target}%")
        print(f"📂 Files created: {len(saved_files)}")
        print(f"\n📝 Test Plan:")
        print(f"   Total Scenarios: {len(strategy['test_scenarios'])}")
        print(f"   Estimated Timeline: {strategy['timeline']['total_days']} days")
        print(f"   Unit Tests: {strategy['test_pyramid']['unit']['count_estimate']}")
        print(f"   Integration Tests: {strategy['test_pyramid']['integration']['count_estimate']}")
        print(f"   E2E Tests: {strategy['test_pyramid']['e2e']['count_estimate']}")
        print("="*64)


if __name__ == '__main__':
    main()
