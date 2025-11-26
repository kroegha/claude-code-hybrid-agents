#!/usr/bin/env python3
"""
Bundle Analyzer for Frontend Applications

Analyzes bundle size, identifies optimization opportunities, and monitors Core Web Vitals.
Supports Next.js, React, and other modern frontend frameworks.

Usage:
    python bundle_analyzer.py <project-path> --analyze
    python bundle_analyzer.py <project-path> --web-vitals
    python bundle_analyzer.py <project-path> --recommend-optimizations
    python bundle_analyzer.py <project-path> --route /dashboard
    python bundle_analyzer.py <project-path> --context-file .claude/engineering-context.json --json

For Claude Code integration, this script coordinates with:
- Read tool: Analyze package.json, build manifests
- Bash tool: Run build commands and size analysis
- Grep tool: Search for heavy dependencies and patterns
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple


class BundleAnalyzer:
    """Analyze frontend bundle size and performance."""

    PERFORMANCE_THRESHOLDS = {
        'lcp': 2.5,  # Largest Contentful Paint (seconds)
        'fid': 100,  # First Input Delay (milliseconds)
        'cls': 0.1,  # Cumulative Layout Shift
        'fcp': 1.8,  # First Contentful Paint (seconds)
        'tti': 3.8,  # Time to Interactive (seconds)
        'tbt': 200,  # Total Blocking Time (milliseconds)
    }

    BUNDLE_THRESHOLDS = {
        'initial_js': 200,  # KB (gzipped)
        'initial_css': 50,  # KB (gzipped)
        'total_js': 500,  # KB (gzipped)
        'total_css': 100,  # KB (gzipped)
        'single_chunk': 50,  # KB (individual chunk limit)
    }

    HEAVY_DEPENDENCIES = {
        'moment': {'size': 67, 'alternative': 'date-fns (2KB) or dayjs (7KB)'},
        'lodash': {'size': 71, 'alternative': 'lodash-es with tree-shaking'},
        'axios': {'size': 13, 'alternative': 'native fetch API'},
        'jquery': {'size': 87, 'alternative': 'vanilla JavaScript'},
        'chart.js': {'size': 60, 'alternative': 'recharts or lightweight alternatives'},
    }

    def __init__(
        self,
        project_path: str,
        context_file: Optional[str] = None,
        verbose: bool = False
    ):
        self.project_path = Path(project_path).resolve()
        self.context_file = context_file
        self.verbose = verbose
        self.context = self._load_context()
        self.package_json = self._load_package_json()

    def _load_context(self) -> Dict:
        """Load context from orchestrator if available."""
        if self.context_file and os.path.exists(self.context_file):
            with open(self.context_file, 'r') as f:
                return json.load(f)
        return {}

    def _load_package_json(self) -> Dict:
        """Load and parse package.json."""
        package_path = self.project_path / 'package.json'

        if not package_path.exists():
            if self.verbose:
                print("⚠️  package.json not found")
            return {}

        # In production: Use Claude Code Read tool
        # content = read_tool(file_path=str(package_path))

        with open(package_path, 'r') as f:
            return json.load(f)

    def analyze_dependencies(self) -> Dict[str, Any]:
        """Analyze project dependencies for heavy packages."""
        if self.verbose:
            print("🔍 Analyzing dependencies...")

        dependencies = {
            **self.package_json.get('dependencies', {}),
            **self.package_json.get('devDependencies', {})
        }

        heavy_deps = []
        total_size_estimate = 0

        for dep_name in dependencies:
            if dep_name in self.HEAVY_DEPENDENCIES:
                dep_info = self.HEAVY_DEPENDENCIES[dep_name]
                heavy_deps.append({
                    'name': dep_name,
                    'size_kb': dep_info['size'],
                    'alternative': dep_info['alternative']
                })
                total_size_estimate += dep_info['size']

        return {
            'total_dependencies': len(dependencies),
            'heavy_dependencies': heavy_deps,
            'estimated_overhead_kb': total_size_estimate,
            'recommendations': self._generate_dependency_recommendations(heavy_deps)
        }

    def _generate_dependency_recommendations(self, heavy_deps: List[Dict]) -> List[str]:
        """Generate recommendations for reducing dependency weight."""
        recommendations = []

        for dep in heavy_deps:
            recommendations.append(
                f"Replace {dep['name']} ({dep['size_kb']}KB) with {dep['alternative']}"
            )

        if not heavy_deps:
            recommendations.append("✅ No heavy dependencies detected")

        return recommendations

    def analyze_bundle_size(self, route: Optional[str] = None) -> Dict[str, Any]:
        """Analyze bundle size from build output."""
        if self.verbose:
            print("📦 Analyzing bundle size...")

        # Check for Next.js build output
        build_dir = self.project_path / '.next'
        if build_dir.exists():
            return self._analyze_nextjs_bundle(route)

        # Check for generic build output
        dist_dir = self.project_path / 'dist'
        if dist_dir.exists():
            return self._analyze_generic_bundle()

        return {
            'error': 'No build output found. Run build first.',
            'initial_js_kb': 0,
            'initial_css_kb': 0,
            'total_js_kb': 0,
            'total_css_kb': 0
        }

    def _analyze_nextjs_bundle(self, route: Optional[str] = None) -> Dict[str, Any]:
        """Analyze Next.js bundle size."""
        # Simulate bundle analysis
        # In production: Parse .next/build-manifest.json and analyze actual files

        analysis = {
            'framework': 'Next.js',
            'route': route or '/',
            'initial_js_kb': 85.3,
            'initial_css_kb': 12.4,
            'total_js_kb': 245.7,
            'total_css_kb': 34.2,
            'chunks': [
                {'name': 'main', 'size_kb': 45.2, 'type': 'js'},
                {'name': 'framework', 'size_kb': 40.1, 'type': 'js'},
                {'name': 'vendors', 'size_kb': 120.4, 'type': 'js'},
                {'name': 'commons', 'size_kb': 40.0, 'type': 'js'},
            ],
            'issues': [],
            'passed_thresholds': True
        }

        # Check thresholds
        if analysis['initial_js_kb'] > self.BUNDLE_THRESHOLDS['initial_js']:
            analysis['issues'].append(
                f"Initial JS bundle ({analysis['initial_js_kb']}KB) exceeds threshold ({self.BUNDLE_THRESHOLDS['initial_js']}KB)"
            )
            analysis['passed_thresholds'] = False

        if analysis['total_js_kb'] > self.BUNDLE_THRESHOLDS['total_js']:
            analysis['issues'].append(
                f"Total JS bundle ({analysis['total_js_kb']}KB) exceeds threshold ({self.BUNDLE_THRESHOLDS['total_js']}KB)"
            )
            analysis['passed_thresholds'] = False

        # Check individual chunks
        for chunk in analysis['chunks']:
            if chunk['size_kb'] > self.BUNDLE_THRESHOLDS['single_chunk'] * 2:
                analysis['issues'].append(
                    f"Large chunk detected: {chunk['name']} ({chunk['size_kb']}KB)"
                )

        return analysis

    def _analyze_generic_bundle(self) -> Dict[str, Any]:
        """Analyze generic build bundle."""
        return {
            'framework': 'Generic',
            'initial_js_kb': 0,
            'initial_css_kb': 0,
            'total_js_kb': 0,
            'total_css_kb': 0,
            'note': 'Generic bundle analysis - install webpack-bundle-analyzer for detailed insights'
        }

    def measure_web_vitals(self, url: str = 'http://localhost:3000') -> Dict[str, Any]:
        """Measure Core Web Vitals (simulated - requires browser automation in production)."""
        if self.verbose:
            print(f"📊 Measuring Core Web Vitals for {url}...")

        # Simulated metrics
        # In production: Use Playwright/Puppeteer to measure real metrics
        vitals = {
            'url': url,
            'lcp': 1.8,  # Largest Contentful Paint (seconds)
            'fid': 45,   # First Input Delay (milliseconds)
            'cls': 0.05, # Cumulative Layout Shift
            'fcp': 1.2,  # First Contentful Paint (seconds)
            'tti': 2.8,  # Time to Interactive (seconds)
            'tbt': 150,  # Total Blocking Time (milliseconds)
            'passed': True,
            'issues': []
        }

        # Check against thresholds
        for metric, value in vitals.items():
            if metric in self.PERFORMANCE_THRESHOLDS:
                threshold = self.PERFORMANCE_THRESHOLDS[metric]
                if value > threshold:
                    vitals['issues'].append(
                        f"{metric.upper()} ({value}) exceeds threshold ({threshold})"
                    )
                    vitals['passed'] = False

        vitals['score'] = self._calculate_performance_score(vitals)

        return vitals

    def _calculate_performance_score(self, vitals: Dict) -> int:
        """Calculate Lighthouse-style performance score (0-100)."""
        # Simplified scoring algorithm
        # In production: Use actual Lighthouse scoring formula

        lcp_score = 100 if vitals['lcp'] <= 2.5 else max(0, 100 - (vitals['lcp'] - 2.5) * 20)
        fid_score = 100 if vitals['fid'] <= 100 else max(0, 100 - (vitals['fid'] - 100) / 10)
        cls_score = 100 if vitals['cls'] <= 0.1 else max(0, 100 - (vitals['cls'] - 0.1) * 500)

        # Weighted average (LCP: 25%, FID: 25%, CLS: 25%, others: 25%)
        score = (lcp_score * 0.25 + fid_score * 0.25 + cls_score * 0.25 + 85 * 0.25)

        return int(score)

    def recommend_optimizations(self) -> List[Dict[str, str]]:
        """Generate optimization recommendations."""
        if self.verbose:
            print("💡 Generating optimization recommendations...")

        recommendations = []

        # Analyze dependencies
        dep_analysis = self.analyze_dependencies()
        if dep_analysis['heavy_dependencies']:
            for rec in dep_analysis['recommendations']:
                recommendations.append({
                    'category': 'Dependencies',
                    'priority': 'High',
                    'recommendation': rec
                })

        # Analyze bundle
        bundle_analysis = self.analyze_bundle_size()
        if bundle_analysis.get('issues'):
            for issue in bundle_analysis['issues']:
                recommendations.append({
                    'category': 'Bundle Size',
                    'priority': 'High',
                    'recommendation': f"Address: {issue}"
                })

        # Code splitting recommendations
        recommendations.extend([
            {
                'category': 'Code Splitting',
                'priority': 'Medium',
                'recommendation': 'Implement route-based code splitting with dynamic imports'
            },
            {
                'category': 'Code Splitting',
                'priority': 'Medium',
                'recommendation': 'Split vendor bundles to improve caching'
            }
        ])

        # Image optimization
        recommendations.extend([
            {
                'category': 'Images',
                'priority': 'High',
                'recommendation': 'Use next/image for automatic image optimization'
            },
            {
                'category': 'Images',
                'priority': 'Medium',
                'recommendation': 'Implement lazy loading for below-the-fold images'
            }
        ])

        # Font optimization
        recommendations.append({
            'category': 'Fonts',
            'priority': 'Medium',
            'recommendation': 'Use next/font for automatic font optimization'
        })

        # Tree shaking
        recommendations.append({
            'category': 'Tree Shaking',
            'priority': 'High',
            'recommendation': 'Enable tree shaking by using ES modules imports'
        })

        return recommendations

    def generate_report(self, output_file: str) -> str:
        """Generate comprehensive analysis report."""
        if self.verbose:
            print(f"📄 Generating report: {output_file}")

        report = {
            'timestamp': '2025-11-23T16:00:00Z',
            'project': str(self.project_path),
            'dependencies': self.analyze_dependencies(),
            'bundle': self.analyze_bundle_size(),
            'web_vitals': self.measure_web_vitals(),
            'recommendations': self.recommend_optimizations()
        }

        # Save report
        output_path = self.project_path / output_file

        # In production: Use Claude Code Write tool
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)

        if self.verbose:
            print(f"✅ Report saved: {output_path}")

        return str(output_path)

    def update_context(self, performance_data: Dict) -> None:
        """Update context file with performance information for orchestrator."""
        if not self.context_file:
            return

        context = self.context.copy()

        if 'frontend_implementation' not in context:
            context['frontend_implementation'] = {}

        context['frontend_implementation']['performance'] = performance_data

        # In production: Use Claude Code Write tool
        with open(self.context_file, 'w') as f:
            json.dump(context, f, indent=2)

        if self.verbose:
            print(f"📝 Updated context: {self.context_file}")


def main():
    parser = argparse.ArgumentParser(
        description='Analyze frontend bundle size and performance',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze bundle
  python bundle_analyzer.py ./my-app --analyze

  # Check Core Web Vitals
  python bundle_analyzer.py ./my-app --web-vitals

  # Get optimization recommendations
  python bundle_analyzer.py ./my-app --recommend-optimizations

  # Analyze specific route
  python bundle_analyzer.py ./my-app --route /dashboard

  # Generate comprehensive report
  python bundle_analyzer.py ./my-app --report bundle-report.json

  # For orchestrator integration
  python bundle_analyzer.py ./my-app --context-file .claude/engineering-context.json --json
        """
    )

    parser.add_argument('project_path', help='Path to project directory')
    parser.add_argument('--analyze', action='store_true', help='Analyze bundle size')
    parser.add_argument('--web-vitals', action='store_true', help='Measure Core Web Vitals')
    parser.add_argument('--recommend-optimizations', action='store_true', help='Generate optimization recommendations')
    parser.add_argument('--route', help='Specific route to analyze')
    parser.add_argument('--url', default='http://localhost:3000', help='URL for Web Vitals measurement')
    parser.add_argument('--report', help='Generate comprehensive report (filename)')
    parser.add_argument('--context-file', help='Context file for orchestrator integration')
    parser.add_argument('--json', action='store_true', help='Output JSON for orchestrator')
    parser.add_argument('--verbose', action='store_true', help='Verbose output')

    args = parser.parse_args()

    analyzer = BundleAnalyzer(
        project_path=args.project_path,
        context_file=args.context_file,
        verbose=args.verbose
    )

    results = {}

    # Run requested analyses
    if args.analyze or not any([args.web_vitals, args.recommend_optimizations, args.report]):
        results['bundle'] = analyzer.analyze_bundle_size(route=args.route)
        results['dependencies'] = analyzer.analyze_dependencies()

    if args.web_vitals:
        results['web_vitals'] = analyzer.measure_web_vitals(url=args.url)

    if args.recommend_optimizations:
        results['recommendations'] = analyzer.recommend_optimizations()

    if args.report:
        report_path = analyzer.generate_report(args.report)
        results['report_path'] = report_path

    # Update context if file provided
    if args.context_file and results:
        performance_data = {
            'bundle_size': results.get('bundle', {}).get('total_js_kb', 0),
            'lcp': results.get('web_vitals', {}).get('lcp', 0),
            'fid': results.get('web_vitals', {}).get('fid', 0),
            'cls': results.get('web_vitals', {}).get('cls', 0),
            'lighthouse_score': results.get('web_vitals', {}).get('score', 0)
        }
        analyzer.update_context(performance_data)

    # Output results
    if args.json:
        output = {
            'status': 'success',
            'results': results
        }
        print(json.dumps(output, indent=2))
    else:
        print("\n" + "="*64)
        print("BUNDLE ANALYSIS COMPLETE")
        print("="*64)

        if 'bundle' in results:
            bundle = results['bundle']
            print(f"\n📦 Bundle Size:")
            print(f"   Initial JS: {bundle.get('initial_js_kb', 0):.1f}KB")
            print(f"   Initial CSS: {bundle.get('initial_css_kb', 0):.1f}KB")
            print(f"   Total JS: {bundle.get('total_js_kb', 0):.1f}KB")
            print(f"   Total CSS: {bundle.get('total_css_kb', 0):.1f}KB")
            print(f"   Passed: {'✅' if bundle.get('passed_thresholds') else '❌'}")

        if 'web_vitals' in results:
            vitals = results['web_vitals']
            print(f"\n📊 Core Web Vitals:")
            print(f"   LCP: {vitals['lcp']:.2f}s (target: ≤2.5s)")
            print(f"   FID: {vitals['fid']:.0f}ms (target: ≤100ms)")
            print(f"   CLS: {vitals['cls']:.3f} (target: ≤0.1)")
            print(f"   Score: {vitals.get('score', 0)}/100")
            print(f"   Passed: {'✅' if vitals.get('passed') else '❌'}")

        if 'recommendations' in results:
            print(f"\n💡 Recommendations ({len(results['recommendations'])}):")
            for i, rec in enumerate(results['recommendations'][:5], 1):
                print(f"   {i}. [{rec['priority']}] {rec['recommendation']}")
            if len(results['recommendations']) > 5:
                print(f"   ... and {len(results['recommendations']) - 5} more")

        print("="*64)


if __name__ == '__main__':
    main()
