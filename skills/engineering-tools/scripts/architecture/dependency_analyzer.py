#!/usr/bin/env python3
"""
Dependency Analyzer - Architecture Health & Dependency Analysis Tool
Analyze dependencies, detect circular dependencies, and suggest improvements.
"""

import argparse
import json
import logging
from pathlib import Path
from typing import Dict, List, Set, Any, Tuple
from datetime import datetime
from collections import defaultdict
import re

class DependencyAnalyzer:
    """Analyze project dependencies and architecture health."""

    def __init__(self, project_path: str, output_dir: str = "./architecture"):
        self.project_path = Path(project_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Setup logging
        logging.basicConfig(level=logging.INFO,
                          format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)

        self.dependencies = defaultdict(set)
        self.modules = set()

    def analyze(self) -> Dict[str, Any]:
        """Perform comprehensive dependency analysis."""
        self.logger.info(f"Analyzing dependencies in: {self.project_path}")

        # Build dependency graph
        self._build_dependency_graph()

        results = {
            'project_path': str(self.project_path),
            'timestamp': datetime.now().isoformat(),
            'total_modules': len(self.modules),
            'total_dependencies': sum(len(deps) for deps in self.dependencies.values()),
            'circular_dependencies': self.detect_circular_dependencies(),
            'coupling_metrics': self.calculate_coupling_metrics(),
            'decoupling_recommendations': self.get_decoupling_recommendations(),
            'dependency_graph': self._serialize_graph()
        }

        self._save_results(results)
        return results

    def _build_dependency_graph(self):
        """Build dependency graph from source code."""
        # Analyze JavaScript/TypeScript files
        for file in self.project_path.rglob('*.ts'):
            if 'node_modules' not in str(file) and '.next' not in str(file):
                self._analyze_ts_file(file)

        for file in self.project_path.rglob('*.tsx'):
            if 'node_modules' not in str(file) and '.next' not in str(file):
                self._analyze_ts_file(file)

        for file in self.project_path.rglob('*.js'):
            if 'node_modules' not in str(file):
                self._analyze_js_file(file)

        # Analyze Python files
        for file in self.project_path.rglob('*.py'):
            if 'venv' not in str(file) and '__pycache__' not in str(file):
                self._analyze_py_file(file)

    def _analyze_ts_file(self, file_path: Path):
        """Analyze TypeScript/JavaScript file for imports."""
        try:
            with open(file_path) as f:
                content = f.read()

            module_name = str(file_path.relative_to(self.project_path))
            self.modules.add(module_name)

            # Extract imports
            import_patterns = [
                r"import\s+.*\s+from\s+['\"](.+?)['\"]",  # ES6 imports
                r"require\(['\"](.+?)['\"]\)",  # CommonJS require
                r"import\(['\"](.+?)['\"]\)"  # Dynamic imports
            ]

            for pattern in import_patterns:
                matches = re.findall(pattern, content)
                for match in matches:
                    # Filter out external dependencies
                    if not match.startswith('.') and not match.startswith('@/'):
                        continue

                    # Resolve relative imports
                    if match.startswith('.'):
                        dep_path = (file_path.parent / match).resolve()
                        try:
                            dep_module = str(dep_path.relative_to(self.project_path))
                            self.dependencies[module_name].add(dep_module)
                        except ValueError:
                            pass

        except Exception as e:
            self.logger.warning(f"Error analyzing {file_path}: {e}")

    def _analyze_js_file(self, file_path: Path):
        """Analyze JavaScript file for imports."""
        self._analyze_ts_file(file_path)  # Same logic

    def _analyze_py_file(self, file_path: Path):
        """Analyze Python file for imports."""
        try:
            with open(file_path) as f:
                content = f.read()

            module_name = str(file_path.relative_to(self.project_path))
            self.modules.add(module_name)

            # Extract imports
            import_patterns = [
                r"from\s+(\S+)\s+import",  # from X import Y
                r"import\s+(\S+)",  # import X
            ]

            for pattern in import_patterns:
                matches = re.findall(pattern, content)
                for match in matches:
                    # Filter to project imports only
                    if match.startswith('.'):
                        # Relative import - resolve it
                        parts = match.split('.')
                        if len(parts) > 1:
                            dep_module = '/'.join(parts[1:]) + '.py'
                            self.dependencies[module_name].add(dep_module)

        except Exception as e:
            self.logger.warning(f"Error analyzing {file_path}: {e}")

    def detect_circular_dependencies(self) -> List[List[str]]:
        """Detect circular dependencies using DFS."""
        circular_deps = []
        visited = set()
        rec_stack = set()

        def dfs(module: str, path: List[str]) -> bool:
            """DFS to detect cycles."""
            if module in rec_stack:
                # Found cycle - extract it
                cycle_start = path.index(module)
                cycle = path[cycle_start:] + [module]
                circular_deps.append(cycle)
                return True

            if module in visited:
                return False

            visited.add(module)
            rec_stack.add(module)
            path.append(module)

            for dep in self.dependencies.get(module, []):
                if dfs(dep, path.copy()):
                    pass  # Continue searching for more cycles

            rec_stack.remove(module)
            return False

        for module in self.modules:
            if module not in visited:
                dfs(module, [])

        return circular_deps

    def calculate_coupling_metrics(self) -> Dict[str, Any]:
        """Calculate coupling and cohesion metrics."""
        if not self.modules:
            return {'efferent_coupling': {}, 'afferent_coupling': {}, 'instability': {}}

        # Efferent coupling (Ce): number of outgoing dependencies
        efferent = {module: len(self.dependencies.get(module, set()))
                   for module in self.modules}

        # Afferent coupling (Ca): number of incoming dependencies
        afferent = defaultdict(int)
        for module, deps in self.dependencies.items():
            for dep in deps:
                afferent[dep] += 1

        # Instability (I = Ce / (Ce + Ca))
        # I = 0: maximally stable (many incoming, few outgoing)
        # I = 1: maximally unstable (few incoming, many outgoing)
        instability = {}
        for module in self.modules:
            ce = efferent.get(module, 0)
            ca = afferent.get(module, 0)
            total = ce + ca
            instability[module] = ce / total if total > 0 else 0

        return {
            'efferent_coupling': efferent,
            'afferent_coupling': dict(afferent),
            'instability': instability,
            'summary': {
                'avg_efferent': sum(efferent.values()) / len(efferent) if efferent else 0,
                'avg_afferent': sum(afferent.values()) / len(afferent) if afferent else 0,
                'avg_instability': sum(instability.values()) / len(instability) if instability else 0
            }
        }

    def get_decoupling_recommendations(self) -> List[Dict[str, str]]:
        """Generate decoupling recommendations."""
        recommendations = []

        # Check for circular dependencies
        circular = self.detect_circular_dependencies()
        if circular:
            recommendations.append({
                'type': 'circular_dependency',
                'severity': 'high',
                'description': f"Found {len(circular)} circular dependencies",
                'suggestion': 'Break cycles by introducing interfaces or extracting shared functionality'
            })

        # Check coupling metrics
        metrics = self.calculate_coupling_metrics()
        high_efferent = [(m, c) for m, c in metrics['efferent_coupling'].items() if c > 10]

        if high_efferent:
            recommendations.append({
                'type': 'high_coupling',
                'severity': 'medium',
                'description': f"{len(high_efferent)} modules have high efferent coupling (>10 dependencies)",
                'suggestion': 'Consider breaking down large modules or using dependency injection'
            })

        # Check instability
        unstable = [(m, i) for m, i in metrics['instability'].items() if i > 0.8]
        if len(unstable) > len(self.modules) * 0.3:  # More than 30% unstable
            recommendations.append({
                'type': 'high_instability',
                'severity': 'low',
                'description': f"{len(unstable)} modules are highly unstable (I > 0.8)",
                'suggestion': 'Review module responsibilities and consider stabilizing core modules'
            })

        return recommendations

    def security_audit(self) -> Dict[str, Any]:
        """Perform basic security audit of dependencies."""
        audit_results = {
            'timestamp': datetime.now().isoformat(),
            'package_managers_found': [],
            'outdated_packages': [],
            'vulnerabilities': []
        }

        # Check package.json
        package_json = self.project_path / 'package.json'
        if package_json.exists():
            audit_results['package_managers_found'].append('npm/yarn')
            # In real implementation, would run npm audit
            audit_results['recommendation'] = 'Run: npm audit fix'

        # Check requirements.txt
        requirements = self.project_path / 'requirements.txt'
        if requirements.exists():
            audit_results['package_managers_found'].append('pip')
            # In real implementation, would run safety check
            audit_results['recommendation'] = 'Run: safety check -r requirements.txt'

        # Check go.mod
        go_mod = self.project_path / 'go.mod'
        if go_mod.exists():
            audit_results['package_managers_found'].append('go modules')
            audit_results['recommendation'] = 'Run: go list -json -m all | nancy sleuth'

        return audit_results

    def _serialize_graph(self) -> Dict[str, List[str]]:
        """Serialize dependency graph for output."""
        return {module: list(deps) for module, deps in self.dependencies.items()}

    def _save_results(self, results: Dict[str, Any]):
        """Save analysis results."""
        # Save JSON
        json_file = self.output_dir / 'dependency-analysis.json'
        with open(json_file, 'w') as f:
            json.dump(results, f, indent=2)

        # Save Markdown report
        md_file = self.output_dir / 'dependency-analysis.md'
        with open(md_file, 'w') as f:
            f.write(self._generate_markdown_report(results))

        # Generate dependency graph (simple text representation)
        graph_file = self.output_dir / 'dependency-graph.txt'
        with open(graph_file, 'w') as f:
            f.write(self._generate_text_graph())

        self.logger.info(f"Results saved to: {self.output_dir}/")

    def _generate_markdown_report(self, results: Dict[str, Any]) -> str:
        """Generate markdown analysis report."""
        report = f"""# Dependency Analysis Report

**Generated**: {results['timestamp']}
**Project**: {results['project_path']}

## Summary

- **Total Modules**: {results['total_modules']}
- **Total Dependencies**: {results['total_dependencies']}
- **Circular Dependencies**: {len(results['circular_dependencies'])}

## Coupling Metrics

### Average Metrics
- **Efferent Coupling (Ce)**: {results['coupling_metrics']['summary']['avg_efferent']:.2f}
- **Afferent Coupling (Ca)**: {results['coupling_metrics']['summary']['avg_afferent']:.2f}
- **Instability (I)**: {results['coupling_metrics']['summary']['avg_instability']:.2f}

## Circular Dependencies

"""
        if results['circular_dependencies']:
            for i, cycle in enumerate(results['circular_dependencies'], 1):
                report += f"{i}. {' → '.join(cycle)}\n"
        else:
            report += "✅ No circular dependencies detected\n"

        report += "\n## Decoupling Recommendations\n\n"
        if results['decoupling_recommendations']:
            for rec in results['decoupling_recommendations']:
                report += f"""### {rec['type'].replace('_', ' ').title()}

**Severity**: {rec['severity'].upper()}

**Description**: {rec['description']}

**Suggestion**: {rec['suggestion']}

"""
        else:
            report += "✅ No major decoupling recommendations\n"

        return report

    def _generate_text_graph(self) -> str:
        """Generate simple text dependency graph."""
        graph = "# Dependency Graph\n\n"
        for module in sorted(self.modules):
            deps = self.dependencies.get(module, set())
            if deps:
                graph += f"{module}:\n"
                for dep in sorted(deps):
                    graph += f"  → {dep}\n"
                graph += "\n"
        return graph

    def generate_graphviz_dot(self) -> str:
        """Generate Graphviz DOT format for visualization."""
        dot = "digraph dependencies {\n"
        dot += "  rankdir=LR;\n"
        dot += "  node [shape=box];\n\n"

        for module, deps in self.dependencies.items():
            module_id = module.replace('/', '_').replace('.', '_')
            for dep in deps:
                dep_id = dep.replace('/', '_').replace('.', '_')
                dot += f'  "{module_id}" -> "{dep_id}";\n'

        dot += "}\n"

        # Save to file
        dot_file = self.output_dir / 'dependency-graph.dot'
        with open(dot_file, 'w') as f:
            f.write(dot)

        self.logger.info(f"Graphviz DOT file saved to: {dot_file}")
        self.logger.info("Generate SVG with: dot -Tsvg dependency-graph.dot -o dependency-graph.svg")

        return dot


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Dependency Analyzer')
    parser.add_argument('project_path', help='Path to project directory')
    parser.add_argument('--analyze', action='store_true', help='Perform full analysis')
    parser.add_argument('--check-circular', action='store_true', help='Check for circular dependencies')
    parser.add_argument('--security-audit', action='store_true', help='Perform security audit')
    parser.add_argument('--graph', action='store_true', help='Generate dependency graph')
    parser.add_argument('--output', default='./architecture', help='Output directory')
    parser.add_argument('--json', action='store_true', help='Output JSON')

    args = parser.parse_args()

    analyzer = DependencyAnalyzer(args.project_path, args.output)

    if args.security_audit:
        results = analyzer.security_audit()
        print(json.dumps(results, indent=2))

    elif args.check_circular:
        analyzer._build_dependency_graph()
        circular = analyzer.detect_circular_dependencies()
        if circular:
            print(f"❌ Found {len(circular)} circular dependencies:")
            for i, cycle in enumerate(circular, 1):
                print(f"{i}. {' → '.join(cycle)}")
        else:
            print("✅ No circular dependencies detected")

    elif args.graph:
        analyzer._build_dependency_graph()
        dot = analyzer.generate_graphviz_dot()
        print(f"Graph saved to: {args.output}/dependency-graph.dot")
        print("Generate SVG with: dot -Tsvg dependency-graph.dot -o dependency-graph.svg")

    else:  # Full analysis
        results = analyzer.analyze()
        if args.json:
            print(json.dumps(results, indent=2))
        else:
            print(f"\n✅ Dependency Analysis Complete!")
            print(f"Results saved to: {args.output}/")
            print(f"- JSON: dependency-analysis.json")
            print(f"- Report: dependency-analysis.md")
            print(f"- Graph: dependency-graph.txt")


if __name__ == '__main__':
    main()
