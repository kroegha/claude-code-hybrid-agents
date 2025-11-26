#!/usr/bin/env python3
"""
API Load Tester - Performance & Security Testing Tool
Load testing, security scanning, and API endpoint testing.
"""

import argparse
import json
import logging
import time
import statistics
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from enum import Enum
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    import requests
except ImportError:
    print("Error: requests library not installed")
    print("Install with: pip install requests")
    exit(1)

class TestType(Enum):
    LOAD = "load"
    SECURITY = "security"
    ENDPOINT = "endpoint"
    FULL = "full"

class LoadTester:
    """API load testing and security scanning tool."""

    def __init__(self, base_url: str, output_dir: str = "./reports"):
        self.base_url = base_url.rstrip('/')
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Setup logging
        logging.basicConfig(level=logging.INFO,
                          format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)

        self.results = {
            'base_url': self.base_url,
            'timestamp': datetime.now().isoformat(),
            'tests': []
        }

    def run_load_test(self, endpoint: str = '/', duration_seconds: int = 60,
                     concurrent_users: int = 10, method: str = 'GET',
                     auth_token: Optional[str] = None) -> Dict[str, Any]:
        """Run load test on endpoint."""
        self.logger.info(f"Running load test: {concurrent_users} users for {duration_seconds}s")

        url = f"{self.base_url}{endpoint}"
        headers = {}
        if auth_token:
            headers['Authorization'] = f'Bearer {auth_token}'

        start_time = time.time()
        end_time = start_time + duration_seconds

        latencies = []
        status_codes = {}
        errors = []
        total_requests = 0
        successful_requests = 0

        def make_request():
            """Make single request and record metrics."""
            nonlocal total_requests, successful_requests
            try:
                req_start = time.time()
                response = requests.request(method, url, headers=headers, timeout=10)
                latency = (time.time() - req_start) * 1000  # Convert to ms

                total_requests += 1
                latencies.append(latency)

                status = response.status_code
                status_codes[status] = status_codes.get(status, 0) + 1

                if 200 <= status < 300:
                    successful_requests += 1

                return {'success': True, 'latency': latency, 'status': status}
            except Exception as e:
                total_requests += 1
                errors.append(str(e))
                return {'success': False, 'error': str(e)}

        # Run concurrent requests
        with ThreadPoolExecutor(max_workers=concurrent_users) as executor:
            futures = []

            while time.time() < end_time:
                for _ in range(concurrent_users):
                    if time.time() < end_time:
                        future = executor.submit(make_request)
                        futures.append(future)

                # Small delay to prevent overwhelming
                time.sleep(0.1)

            # Wait for all requests to complete
            for future in as_completed(futures):
                future.result()

        # Calculate metrics
        actual_duration = time.time() - start_time
        throughput = total_requests / actual_duration if actual_duration > 0 else 0
        success_rate = (successful_requests / total_requests * 100) if total_requests > 0 else 0

        results = {
            'test_type': 'load_test',
            'endpoint': endpoint,
            'duration': actual_duration,
            'concurrent_users': concurrent_users,
            'total_requests': total_requests,
            'successful_requests': successful_requests,
            'failed_requests': total_requests - successful_requests,
            'success_rate': success_rate,
            'throughput': throughput,
            'latency': {
                'min': min(latencies) if latencies else 0,
                'max': max(latencies) if latencies else 0,
                'mean': statistics.mean(latencies) if latencies else 0,
                'median': statistics.median(latencies) if latencies else 0,
                'p95': statistics.quantiles(latencies, n=20)[18] if len(latencies) > 20 else (max(latencies) if latencies else 0),
                'p99': statistics.quantiles(latencies, n=100)[98] if len(latencies) > 100 else (max(latencies) if latencies else 0)
            },
            'status_codes': status_codes,
            'errors': errors[:10]  # Keep first 10 errors
        }

        self.results['tests'].append(results)
        return results

    def run_security_scan(self) -> Dict[str, Any]:
        """Run basic security scan (OWASP Top 10 checks)."""
        self.logger.info("Running security scan...")

        vulnerabilities = []

        # 1. Check for HTTPS
        parsed_url = urlparse(self.base_url)
        if parsed_url.scheme != 'https':
            vulnerabilities.append({
                'severity': 'high',
                'category': 'A02:2021 - Cryptographic Failures',
                'description': 'API is not using HTTPS',
                'recommendation': 'Always use HTTPS for API endpoints'
            })

        # 2. Check security headers
        try:
            response = requests.get(self.base_url, timeout=5)
            headers = response.headers

            required_headers = {
                'Strict-Transport-Security': 'HSTS not enabled',
                'X-Content-Type-Options': 'X-Content-Type-Options not set',
                'X-Frame-Options': 'X-Frame-Options not set',
                'Content-Security-Policy': 'CSP not configured'
            }

            for header, message in required_headers.items():
                if header not in headers:
                    vulnerabilities.append({
                        'severity': 'medium',
                        'category': 'A05:2021 - Security Misconfiguration',
                        'description': message,
                        'recommendation': f'Set {header} header'
                    })

        except Exception as e:
            self.logger.warning(f"Error checking headers: {e}")

        # 3. Check for common vulnerable endpoints
        vulnerable_endpoints = [
            '/admin', '/phpmyadmin', '/.git', '/.env',
            '/api/swagger', '/api/docs', '/debug'
        ]

        for endpoint in vulnerable_endpoints:
            try:
                response = requests.get(f"{self.base_url}{endpoint}", timeout=5)
                if response.status_code == 200:
                    vulnerabilities.append({
                        'severity': 'high',
                        'category': 'A01:2021 - Broken Access Control',
                        'description': f'Exposed endpoint: {endpoint}',
                        'recommendation': 'Restrict access to administrative endpoints'
                    })
            except:
                pass

        # 4. Rate limiting check
        try:
            responses = []
            for _ in range(50):
                r = requests.get(self.base_url, timeout=5)
                responses.append(r.status_code)

            if all(code != 429 for code in responses):
                vulnerabilities.append({
                    'severity': 'medium',
                    'category': 'A04:2021 - Insecure Design',
                    'description': 'No rate limiting detected',
                    'recommendation': 'Implement rate limiting to prevent abuse'
                })
        except Exception as e:
            self.logger.warning(f"Error checking rate limiting: {e}")

        results = {
            'test_type': 'security_scan',
            'timestamp': datetime.now().isoformat(),
            'vulnerabilities_found': len(vulnerabilities),
            'vulnerabilities': vulnerabilities,
            'owasp_compliance': f"{max(0, 100 - len(vulnerabilities) * 10)}%"
        }

        self.results['tests'].append(results)
        return results

    def test_endpoint(self, endpoint: str, method: str = 'GET',
                     auth_token: Optional[str] = None) -> Dict[str, Any]:
        """Test single endpoint."""
        self.logger.info(f"Testing endpoint: {method} {endpoint}")

        url = f"{self.base_url}{endpoint}"
        headers = {}
        if auth_token:
            headers['Authorization'] = f'Bearer {auth_token}'

        try:
            start_time = time.time()
            response = requests.request(method, url, headers=headers, timeout=10)
            latency = (time.time() - start_time) * 1000

            results = {
                'test_type': 'endpoint_test',
                'endpoint': endpoint,
                'method': method,
                'status_code': response.status_code,
                'latency_ms': latency,
                'response_size': len(response.content),
                'headers': dict(response.headers),
                'success': 200 <= response.status_code < 300
            }

        except Exception as e:
            results = {
                'test_type': 'endpoint_test',
                'endpoint': endpoint,
                'method': method,
                'error': str(e),
                'success': False
            }

        self.results['tests'].append(results)
        return results

    def save_results(self, filename: Optional[str] = None):
        """Save test results to file."""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'load-test-{timestamp}.json'

        output_file = self.output_dir / filename
        with open(output_file, 'w') as f:
            json.dump(self.results, f, indent=2)

        self.logger.info(f"Results saved to: {output_file}")

        # Also generate markdown report
        md_file = output_file.with_suffix('.md')
        with open(md_file, 'w') as f:
            f.write(self._generate_markdown_report())

        self.logger.info(f"Report saved to: {md_file}")

    def _generate_markdown_report(self) -> str:
        """Generate markdown report."""
        report = f"""# API Test Report

**URL**: {self.results['base_url']}
**Timestamp**: {self.results['timestamp']}

## Test Summary

Total tests run: {len(self.results['tests'])}

"""

        for test in self.results['tests']:
            if test['test_type'] == 'load_test':
                report += f"""### Load Test: {test['endpoint']}

**Configuration:**
- Duration: {test['duration']:.2f}s
- Concurrent Users: {test['concurrent_users']}
- Total Requests: {test['total_requests']}

**Results:**
- Success Rate: {test['success_rate']:.1f}%
- Throughput: {test['throughput']:.1f} req/s
- Latency (p50): {test['latency']['median']:.1f}ms
- Latency (p95): {test['latency']['p95']:.1f}ms
- Latency (p99): {test['latency']['p99']:.1f}ms

**Status Codes:**
"""
                for code, count in test['status_codes'].items():
                    report += f"- {code}: {count}\n"

                if test['errors']:
                    report += f"\n**Errors** ({len(test['errors'])}):\n"
                    for error in test['errors'][:5]:
                        report += f"- {error}\n"

                report += "\n"

            elif test['test_type'] == 'security_scan':
                report += f"""### Security Scan

**Vulnerabilities Found**: {test['vulnerabilities_found']}
**OWASP Compliance**: {test['owasp_compliance']}

"""
                if test['vulnerabilities']:
                    report += "**Vulnerabilities:**\n\n"
                    for vuln in test['vulnerabilities']:
                        report += f"**{vuln['severity'].upper()}** - {vuln['category']}\n"
                        report += f"- Description: {vuln['description']}\n"
                        report += f"- Recommendation: {vuln['recommendation']}\n\n"
                else:
                    report += "✅ No vulnerabilities detected\n\n"

            elif test['test_type'] == 'endpoint_test':
                status_emoji = "✅" if test.get('success') else "❌"
                report += f"""### Endpoint Test: {test['method']} {test['endpoint']} {status_emoji}

- Status Code: {test.get('status_code', 'ERROR')}
- Latency: {test.get('latency_ms', 0):.1f}ms
- Response Size: {test.get('response_size', 0)} bytes

"""

        return report


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='API Load Tester')
    parser.add_argument('url', help='API base URL')
    parser.add_argument('--endpoint', default='/', help='Endpoint to test')
    parser.add_argument('--method', default='GET', choices=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'],
                       help='HTTP method')
    parser.add_argument('--duration', type=int, default=60, help='Test duration in seconds')
    parser.add_argument('--users', type=int, default=10, help='Concurrent users')
    parser.add_argument('--auth-token', help='Bearer token for authentication')
    parser.add_argument('--security-scan', action='store_true', help='Run security scan')
    parser.add_argument('--full-test', action='store_true', help='Run all tests')
    parser.add_argument('--report', help='Output report filename')
    parser.add_argument('--json', action='store_true', help='Output JSON only')

    args = parser.parse_args()

    tester = LoadTester(args.url)

    if args.full_test or (not args.security_scan):
        # Run load test
        load_results = tester.run_load_test(
            endpoint=args.endpoint,
            duration_seconds=args.duration,
            concurrent_users=args.users,
            method=args.method,
            auth_token=args.auth_token
        )

        if not args.json:
            print(f"\n✅ Load Test Complete")
            print(f"Success Rate: {load_results['success_rate']:.1f}%")
            print(f"Throughput: {load_results['throughput']:.1f} req/s")
            print(f"Latency (p95): {load_results['latency']['p95']:.1f}ms")

    if args.full_test or args.security_scan:
        # Run security scan
        security_results = tester.run_security_scan()

        if not args.json:
            print(f"\n🔒 Security Scan Complete")
            print(f"Vulnerabilities: {security_results['vulnerabilities_found']}")
            print(f"OWASP Compliance: {security_results['owasp_compliance']}")

    # Save results
    tester.save_results(args.report)

    if args.json:
        print(json.dumps(tester.results, indent=2))
    else:
        print(f"\n📊 Results saved to: {tester.output_dir}/")


if __name__ == '__main__':
    main()
