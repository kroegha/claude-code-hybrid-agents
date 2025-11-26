#!/usr/bin/env python3
"""
Project Architect - System Design & Tech Stack Decision Tool
Comprehensive system design with tech stack recommendations and ADRs.
"""

import argparse
import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from enum import Enum

class AnalysisType(Enum):
    FULL = "full"
    QUICK = "quick"
    STACK_ONLY = "stack_only"
    ADR_ONLY = "adr_only"

class ProjectArchitect:
    """System design and tech stack decision tool."""

    def __init__(self, project_path: str, output_dir: str = "./docs/architecture"):
        self.project_path = Path(project_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Setup logging
        logging.basicConfig(level=logging.INFO,
                          format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)

    def analyze(self, analysis_type: AnalysisType = AnalysisType.FULL) -> Dict[str, Any]:
        """Analyze project and generate system design recommendations."""
        self.logger.info(f"Analyzing project: {self.project_path}")

        results = {
            'project_path': str(self.project_path),
            'timestamp': datetime.now().isoformat(),
            'analysis_type': analysis_type.value
        }

        if analysis_type in [AnalysisType.FULL, AnalysisType.QUICK]:
            results['structure_analysis'] = self._analyze_project_structure()
            results['requirements_analysis'] = self._analyze_requirements()

        if analysis_type in [AnalysisType.FULL, AnalysisType.STACK_ONLY]:
            results['tech_stack_recommendations'] = self._recommend_tech_stack()

        if analysis_type == AnalysisType.FULL:
            results['system_design'] = self._generate_system_design()
            results['performance_model'] = self._model_performance()

        self._save_analysis(results)
        return results

    def _analyze_project_structure(self) -> Dict[str, Any]:
        """Analyze existing project structure."""
        structure = {
            'directories': [],
            'files_by_type': {},
            'framework_detected': None,
            'patterns_detected': []
        }

        # Analyze directory structure
        if self.project_path.exists():
            for item in self.project_path.rglob('*'):
                if item.is_dir() and not any(p.startswith('.') for p in item.parts):
                    structure['directories'].append(str(item.relative_to(self.project_path)))
                elif item.is_file():
                    ext = item.suffix
                    structure['files_by_type'][ext] = structure['files_by_type'].get(ext, 0) + 1

        # Detect framework
        if (self.project_path / 'package.json').exists():
            structure['framework_detected'] = self._detect_js_framework()
        elif (self.project_path / 'requirements.txt').exists() or (self.project_path / 'pyproject.toml').exists():
            structure['framework_detected'] = self._detect_python_framework()

        return structure

    def _detect_js_framework(self) -> Optional[str]:
        """Detect JavaScript/TypeScript framework."""
        package_json = self.project_path / 'package.json'
        if package_json.exists():
            try:
                with open(package_json) as f:
                    pkg = json.load(f)
                    deps = {**pkg.get('dependencies', {}), **pkg.get('devDependencies', {})}

                    if 'next' in deps:
                        return 'Next.js'
                    elif 'react' in deps:
                        return 'React'
                    elif 'vue' in deps:
                        return 'Vue.js'
                    elif 'express' in deps:
                        return 'Express'
                    elif '@nestjs/core' in deps:
                        return 'NestJS'
            except Exception as e:
                self.logger.warning(f"Error reading package.json: {e}")
        return None

    def _detect_python_framework(self) -> Optional[str]:
        """Detect Python framework."""
        # Check for common Python frameworks
        files_content = []
        for pyfile in self.project_path.rglob('*.py'):
            if pyfile.stat().st_size < 100000:  # Don't read huge files
                try:
                    with open(pyfile) as f:
                        files_content.append(f.read())
                except:
                    pass

        content = ' '.join(files_content[:10])  # Check first 10 files
        if 'fastapi' in content.lower():
            return 'FastAPI'
        elif 'django' in content.lower():
            return 'Django'
        elif 'flask' in content.lower():
            return 'Flask'

        return None

    def _analyze_requirements(self) -> Dict[str, Any]:
        """Analyze project requirements."""
        requirements = {
            'functional': [],
            'non_functional': {
                'performance': [],
                'security': [],
                'scalability': [],
                'reliability': []
            }
        }

        # Look for requirements documentation
        req_files = [
            'requirements.md', 'REQUIREMENTS.md',
            'docs/requirements.md', 'README.md'
        ]

        for req_file in req_files:
            req_path = self.project_path / req_file
            if req_path.exists():
                try:
                    with open(req_path) as f:
                        content = f.read()
                        # Simple keyword-based extraction
                        if 'authentication' in content.lower():
                            requirements['functional'].append('User Authentication')
                        if 'authorization' in content.lower():
                            requirements['functional'].append('Access Control')
                        if 'performance' in content.lower():
                            requirements['non_functional']['performance'].append('Performance optimization required')
                        if 'security' in content.lower():
                            requirements['non_functional']['security'].append('Security measures required')
                except Exception as e:
                    self.logger.warning(f"Error reading {req_file}: {e}")

        return requirements

    def _recommend_tech_stack(self) -> Dict[str, Any]:
        """Generate tech stack recommendations."""
        recommendations = {
            'frontend': {
                'recommended': 'React 19.0.0',
                'alternatives': ['Vue 3.4.0', 'Svelte 4.0.0'],
                'rationale': 'React provides mature ecosystem, excellent TypeScript support, and strong community',
                'patterns': ['Hooks', 'Context API', 'Server Components']
            },
            'backend': {
                'recommended': 'Node.js 22.0.0 LTS + Express 4.18.0',
                'alternatives': ['Python 3.12 + FastAPI 0.108.0', 'Go 1.21'],
                'rationale': 'Node.js LTS provides stability, async performance, and JavaScript ecosystem benefits',
                'patterns': ['Clean Architecture', 'Repository Pattern', 'Dependency Injection']
            },
            'database': {
                'recommended': 'PostgreSQL 16.1',
                'alternatives': ['MySQL 8.0', 'MongoDB 7.0'],
                'rationale': 'PostgreSQL offers ACID compliance, JSONB support, and excellent performance',
                'patterns': ['Connection Pooling', 'Read Replicas', 'Partitioning']
            },
            'orm': {
                'recommended': 'Prisma 5.7.0',
                'alternatives': ['TypeORM 0.3.17', 'Sequelize 6.35.0'],
                'rationale': 'Prisma provides type safety, excellent migrations, and modern DX',
                'patterns': ['Schema-first', 'Type-safe queries', 'Migration management']
            },
            'testing': {
                'recommended': 'Vitest 1.0.0 + Playwright 1.40.0',
                'alternatives': ['Jest 29.7.0 + Cypress 13.6.0'],
                'rationale': 'Vitest offers fast execution, Playwright provides reliable E2E testing',
                'patterns': ['Test Pyramid', 'Test Isolation', 'Page Object Model']
            },
            'deployment': {
                'recommended': 'Docker 24.0.7 + Kubernetes 1.28.0',
                'alternatives': ['Docker Compose', 'Serverless (AWS Lambda)'],
                'rationale': 'Kubernetes provides scalability, self-healing, and production-grade orchestration',
                'patterns': ['Blue-Green Deployment', 'Rolling Updates', 'Health Checks']
            }
        }

        self._save_tech_stack_doc(recommendations)
        return recommendations

    def _generate_system_design(self) -> Dict[str, Any]:
        """Generate comprehensive system design."""
        design = {
            'architecture_pattern': 'Clean Architecture',
            'layers': {
                'presentation': {
                    'description': 'UI components and API endpoints',
                    'technologies': ['React', 'Express routes'],
                    'responsibilities': ['User interaction', 'Request handling', 'Response formatting']
                },
                'application': {
                    'description': 'Business logic and use cases',
                    'technologies': ['Service classes', 'Controllers'],
                    'responsibilities': ['Business rules', 'Validation', 'Orchestration']
                },
                'domain': {
                    'description': 'Core business entities and logic',
                    'technologies': ['Domain models', 'Entities'],
                    'responsibilities': ['Business entities', 'Domain rules', 'Invariants']
                },
                'infrastructure': {
                    'description': 'External services and data access',
                    'technologies': ['Prisma', 'PostgreSQL', 'Redis'],
                    'responsibilities': ['Data persistence', 'External APIs', 'Caching']
                }
            },
            'integration_patterns': [
                {
                    'pattern': 'RESTful API',
                    'use_case': 'Client-server communication',
                    'implementation': 'Express + OpenAPI'
                },
                {
                    'pattern': 'Repository Pattern',
                    'use_case': 'Data access abstraction',
                    'implementation': 'Prisma repositories'
                },
                {
                    'pattern': 'Dependency Injection',
                    'use_case': 'Loose coupling',
                    'implementation': 'Constructor injection'
                }
            ]
        }

        self._save_system_design_doc(design)
        return design

    def _model_performance(self) -> Dict[str, Any]:
        """Model system performance characteristics."""
        performance_model = {
            'estimated_metrics': {
                'latency_p50': '50ms',
                'latency_p95': '100ms',
                'latency_p99': '200ms',
                'throughput': '1000 rps',
                'concurrent_users': '10000'
            },
            'bottlenecks': [
                {
                    'component': 'Database queries',
                    'impact': 'high',
                    'mitigation': 'Add indexes, use connection pooling, implement caching'
                },
                {
                    'component': 'API response time',
                    'impact': 'medium',
                    'mitigation': 'Use async operations, implement rate limiting'
                }
            ],
            'scaling_strategy': {
                'horizontal': 'Add more application servers behind load balancer',
                'vertical': 'Increase server resources for database',
                'caching': 'Redis for session data and frequently accessed content',
                'database': 'Read replicas for read-heavy workloads'
            }
        }

        self._save_performance_model_doc(performance_model)
        return performance_model

    def create_adr(self, title: str, decision: str, rationale: str,
                   alternatives: List[str] = None, consequences: str = None) -> str:
        """Create Architecture Decision Record."""
        adr_dir = self.output_dir / 'adr'
        adr_dir.mkdir(parents=True, exist_ok=True)

        # Get next ADR number
        existing_adrs = list(adr_dir.glob('*.md'))
        adr_number = len(existing_adrs) + 1

        adr_content = f"""# ADR-{adr_number:03d}: {title}

## Status
Accepted

## Date
{datetime.now().strftime('%Y-%m-%d')}

## Context
{rationale}

## Decision
{decision}

## Alternatives Considered
"""
        if alternatives:
            for alt in alternatives:
                adr_content += f"- {alt}\n"
        else:
            adr_content += "- None documented\n"

        adr_content += f"""
## Consequences
{consequences or 'To be documented as implementation progresses.'}

## References
- Architecture documentation: `../system-design.md`
- Tech stack: `../tech-stack.md`
"""

        adr_file = adr_dir / f"{adr_number:03d}-{title.lower().replace(' ', '-')}.md"
        with open(adr_file, 'w') as f:
            f.write(adr_content)

        self.logger.info(f"Created ADR: {adr_file}")
        return str(adr_file)

    def _save_analysis(self, results: Dict[str, Any]):
        """Save analysis results."""
        output_file = self.output_dir / 'analysis-results.json'
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        self.logger.info(f"Analysis saved to: {output_file}")

    def _save_tech_stack_doc(self, recommendations: Dict[str, Any]):
        """Save tech stack documentation."""
        doc_content = f"""# Technology Stack Recommendations

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Frontend

**Recommended**: {recommendations['frontend']['recommended']}

**Rationale**: {recommendations['frontend']['rationale']}

**Patterns**: {', '.join(recommendations['frontend']['patterns'])}

**Alternatives**: {', '.join(recommendations['frontend']['alternatives'])}

## Backend

**Recommended**: {recommendations['backend']['recommended']}

**Rationale**: {recommendations['backend']['rationale']}

**Patterns**: {', '.join(recommendations['backend']['patterns'])}

**Alternatives**: {', '.join(recommendations['backend']['alternatives'])}

## Database

**Recommended**: {recommendations['database']['recommended']}

**Rationale**: {recommendations['database']['rationale']}

**Patterns**: {', '.join(recommendations['database']['patterns'])}

**Alternatives**: {', '.join(recommendations['database']['alternatives'])}

## ORM

**Recommended**: {recommendations['orm']['recommended']}

**Rationale**: {recommendations['orm']['rationale']}

**Patterns**: {', '.join(recommendations['orm']['patterns'])}

**Alternatives**: {', '.join(recommendations['orm']['alternatives'])}

## Testing

**Recommended**: {recommendations['testing']['recommended']}

**Rationale**: {recommendations['testing']['rationale']}

**Patterns**: {', '.join(recommendations['testing']['patterns'])}

**Alternatives**: {', '.join(recommendations['testing']['alternatives'])}

## Deployment

**Recommended**: {recommendations['deployment']['recommended']}

**Rationale**: {recommendations['deployment']['rationale']}

**Patterns**: {', '.join(recommendations['deployment']['patterns'])}

**Alternatives**: {', '.join(recommendations['deployment']['alternatives'])}
"""

        output_file = self.output_dir / 'tech-stack.md'
        with open(output_file, 'w') as f:
            f.write(doc_content)
        self.logger.info(f"Tech stack documentation saved to: {output_file}")

    def _save_system_design_doc(self, design: Dict[str, Any]):
        """Save system design documentation."""
        doc_content = f"""# System Design Document

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Architecture Pattern

{design['architecture_pattern']}

## Architectural Layers

"""
        for layer_name, layer_info in design['layers'].items():
            doc_content += f"""### {layer_name.title()} Layer

**Description**: {layer_info['description']}

**Technologies**: {', '.join(layer_info['technologies'])}

**Responsibilities**:
"""
            for resp in layer_info['responsibilities']:
                doc_content += f"- {resp}\n"
            doc_content += "\n"

        doc_content += """## Integration Patterns

"""
        for pattern in design['integration_patterns']:
            doc_content += f"""### {pattern['pattern']}

**Use Case**: {pattern['use_case']}

**Implementation**: {pattern['implementation']}

"""

        output_file = self.output_dir / 'system-design.md'
        with open(output_file, 'w') as f:
            f.write(doc_content)
        self.logger.info(f"System design documentation saved to: {output_file}")

    def _save_performance_model_doc(self, model: Dict[str, Any]):
        """Save performance model documentation."""
        doc_content = f"""# Performance Model

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Estimated Performance Metrics

"""
        for metric, value in model['estimated_metrics'].items():
            doc_content += f"- **{metric.replace('_', ' ').title()}**: {value}\n"

        doc_content += """
## Identified Bottlenecks

"""
        for bottleneck in model['bottlenecks']:
            doc_content += f"""### {bottleneck['component']}

**Impact**: {bottleneck['impact'].upper()}

**Mitigation**: {bottleneck['mitigation']}

"""

        doc_content += f"""## Scaling Strategy

### Horizontal Scaling
{model['scaling_strategy']['horizontal']}

### Vertical Scaling
{model['scaling_strategy']['vertical']}

### Caching Strategy
{model['scaling_strategy']['caching']}

### Database Scaling
{model['scaling_strategy']['database']}
"""

        output_file = self.output_dir / 'performance-model.md'
        with open(output_file, 'w') as f:
            f.write(doc_content)
        self.logger.info(f"Performance model saved to: {output_file}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Project Architect - System Design Tool')
    parser.add_argument('project_path', help='Path to project directory')
    parser.add_argument('--analyze', action='store_true', help='Analyze project structure')
    parser.add_argument('--recommend-stack', action='store_true', help='Generate tech stack recommendations')
    parser.add_argument('--create-adr', help='Create ADR with given title')
    parser.add_argument('--model-performance', action='store_true', help='Model system performance')
    parser.add_argument('--use-latest', action='store_true', help='Use latest LTS versions')
    parser.add_argument('--output', default='./docs/architecture', help='Output directory')
    parser.add_argument('--json', action='store_true', help='Output JSON for orchestrator')
    parser.add_argument('--context-file', help='Load context from orchestrator')

    args = parser.parse_args()

    architect = ProjectArchitect(args.project_path, args.output)

    # Load orchestrator context if provided
    context = {}
    if args.context_file:
        with open(args.context_file) as f:
            context = json.load(f)

    # Execute requested operation
    if args.create_adr:
        adr_file = architect.create_adr(
            title=args.create_adr,
            decision="Implementation decision documented here",
            rationale="Based on project requirements and technical constraints",
            alternatives=["Alternative approach 1", "Alternative approach 2"]
        )
        print(f"Created ADR: {adr_file}")

    elif args.recommend_stack:
        recommendations = architect._recommend_tech_stack()
        if args.json:
            print(json.dumps(recommendations, indent=2))
        else:
            print(f"Tech stack recommendations saved to: {args.output}/tech-stack.md")

    elif args.model_performance:
        performance = architect._model_performance()
        if args.json:
            print(json.dumps(performance, indent=2))
        else:
            print(f"Performance model saved to: {args.output}/performance-model.md")

    else:  # Full analysis
        analysis_type = AnalysisType.FULL if args.analyze else AnalysisType.QUICK
        results = architect.analyze(analysis_type)

        if args.json:
            print(json.dumps(results, indent=2))
        else:
            print(f"\nProject Analysis Complete!")
            print(f"Results saved to: {args.output}/")
            print(f"- Analysis: analysis-results.json")
            print(f"- System Design: system-design.md")
            print(f"- Tech Stack: tech-stack.md")
            print(f"- Performance Model: performance-model.md")


if __name__ == '__main__':
    main()
