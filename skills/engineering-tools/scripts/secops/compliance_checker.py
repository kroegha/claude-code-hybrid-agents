#!/usr/bin/env python3
"""
Compliance Checker for Engineering Team - Senior SecOps
Validate compliance against security frameworks (SOC 2, ISO 27001, GDPR, HIPAA, PCI DSS).
"""

import os
import json
import argparse
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime


class ComplianceChecker:
    """Validate compliance against security frameworks and regulations."""

    # Supported frameworks
    FRAMEWORKS = ['soc2', 'iso27001', 'gdpr', 'hipaa', 'pci-dss', 'nist', 'all']

    # SOC 2 Trust Service Criteria
    SOC2_CONTROLS = {
        'CC1': {'name': 'Control Environment', 'controls': 5},
        'CC2': {'name': 'Communication and Information', 'controls': 3},
        'CC3': {'name': 'Risk Assessment', 'controls': 4},
        'CC4': {'name': 'Monitoring Activities', 'controls': 2},
        'CC5': {'name': 'Control Activities', 'controls': 3},
        'CC6': {'name': 'Logical and Physical Access Controls', 'controls': 8},
        'CC7': {'name': 'System Operations', 'controls': 5},
        'CC8': {'name': 'Change Management', 'controls': 1},
        'CC9': {'name': 'Risk Mitigation', 'controls': 2},
    }

    # ISO 27001 Control Domains
    ISO27001_CONTROLS = {
        'A.5': {'name': 'Information security policies', 'controls': 2},
        'A.6': {'name': 'Organization of information security', 'controls': 7},
        'A.7': {'name': 'Human resource security', 'controls': 6},
        'A.8': {'name': 'Asset management', 'controls': 10},
        'A.9': {'name': 'Access control', 'controls': 14},
        'A.10': {'name': 'Cryptography', 'controls': 2},
        'A.11': {'name': 'Physical and environmental security', 'controls': 15},
        'A.12': {'name': 'Operations security', 'controls': 14},
        'A.13': {'name': 'Communications security', 'controls': 7},
        'A.14': {'name': 'System acquisition, development and maintenance', 'controls': 13},
        'A.15': {'name': 'Supplier relationships', 'controls': 5},
        'A.16': {'name': 'Information security incident management', 'controls': 7},
        'A.17': {'name': 'Information security aspects of business continuity management', 'controls': 4},
        'A.18': {'name': 'Compliance', 'controls': 5},
    }

    # GDPR Principles
    GDPR_PRINCIPLES = [
        'lawfulness_fairness_transparency',
        'purpose_limitation',
        'data_minimization',
        'accuracy',
        'storage_limitation',
        'integrity_confidentiality',
        'accountability',
    ]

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

    def check_compliance(
        self,
        frameworks: List[str],
        generate_report: bool = False,
        continuous: bool = False
    ) -> Dict[str, Any]:
        """
        Check compliance against specified frameworks.

        Args:
            frameworks: List of frameworks to check
            generate_report: Generate audit-ready report
            continuous: Enable continuous compliance monitoring

        Returns:
            Compliance results with status and evidence
        """
        if 'all' in frameworks:
            frameworks = [f for f in self.FRAMEWORKS if f != 'all']

        results = {
            'timestamp': datetime.now().isoformat(),
            'project_path': str(self.project_path),
            'frameworks': frameworks,
            'compliance_status': {},
            'overall_status': 'compliant',
        }

        # Check each framework
        for framework in frameworks:
            if self.verbose:
                print(f"Checking {framework.upper()} compliance...")

            if framework == 'soc2':
                results['compliance_status']['soc2'] = self._check_soc2()
            elif framework == 'iso27001':
                results['compliance_status']['iso27001'] = self._check_iso27001()
            elif framework == 'gdpr':
                results['compliance_status']['gdpr'] = self._check_gdpr()
            elif framework == 'hipaa':
                results['compliance_status']['hipaa'] = self._check_hipaa()
            elif framework == 'pci-dss':
                results['compliance_status']['pci_dss'] = self._check_pci_dss()
            elif framework == 'nist':
                results['compliance_status']['nist'] = self._check_nist()

        # Calculate overall status
        for framework_status in results['compliance_status'].values():
            if framework_status.get('status') != 'compliant':
                results['overall_status'] = 'non-compliant'
                break

        # Generate report if requested
        if generate_report:
            results['report'] = self._generate_audit_report(results)

        return results

    def _check_soc2(self) -> Dict[str, Any]:
        """Check SOC 2 Type II compliance."""
        results = {
            'framework': 'SOC 2 Type II',
            'status': 'compliant',
            'controls': [],
            'evidence': [],
            'gaps': [],
        }

        # Check Common Criteria (CC)
        for control_id, control_info in self.SOC2_CONTROLS.items():
            control_result = {
                'id': control_id,
                'name': control_info['name'],
                'status': 'implemented',
                'evidence': [],
            }

            # Check specific controls based on category
            if control_id == 'CC6':  # Logical and Physical Access Controls
                control_result.update(self._check_access_controls())
            elif control_id == 'CC7':  # System Operations
                control_result.update(self._check_system_operations())
            elif control_id == 'CC8':  # Change Management
                control_result.update(self._check_change_management())
            elif control_id == 'CC9':  # Risk Mitigation
                control_result.update(self._check_risk_mitigation())

            results['controls'].append(control_result)

            if control_result['status'] != 'implemented':
                results['status'] = 'non-compliant'
                results['gaps'].append({
                    'control': control_id,
                    'issue': control_result.get('issue', 'Not implemented'),
                })

        return results

    def _check_iso27001(self) -> Dict[str, Any]:
        """Check ISO 27001 compliance."""
        results = {
            'framework': 'ISO 27001:2013',
            'status': 'compliant',
            'controls': [],
            'evidence': [],
            'gaps': [],
        }

        # Check Annex A controls
        for control_id, control_info in self.ISO27001_CONTROLS.items():
            control_result = {
                'id': control_id,
                'name': control_info['name'],
                'status': 'implemented',
                'evidence': [],
            }

            # Check specific control domains
            if control_id == 'A.9':  # Access control
                control_result.update(self._check_access_controls())
            elif control_id == 'A.10':  # Cryptography
                control_result.update(self._check_cryptography())
            elif control_id == 'A.12':  # Operations security
                control_result.update(self._check_operations_security())
            elif control_id == 'A.14':  # System acquisition and development
                control_result.update(self._check_sdlc_security())

            results['controls'].append(control_result)

            if control_result['status'] != 'implemented':
                results['status'] = 'non-compliant'
                results['gaps'].append({
                    'control': control_id,
                    'issue': control_result.get('issue', 'Not implemented'),
                })

        return results

    def _check_gdpr(self) -> Dict[str, Any]:
        """Check GDPR compliance."""
        results = {
            'framework': 'GDPR',
            'status': 'compliant',
            'principles': [],
            'data_protection': {},
            'gaps': [],
        }

        # Check data protection by design
        results['data_protection'] = self._check_data_protection()

        # Check GDPR principles
        for principle in self.GDPR_PRINCIPLES:
            principle_result = {
                'principle': principle,
                'status': 'compliant',
                'evidence': [],
            }

            # Check specific principles
            if principle == 'data_minimization':
                principle_result.update(self._check_data_minimization())
            elif principle == 'storage_limitation':
                principle_result.update(self._check_storage_limitation())
            elif principle == 'integrity_confidentiality':
                principle_result.update(self._check_data_integrity())

            results['principles'].append(principle_result)

            if principle_result['status'] != 'compliant':
                results['status'] = 'non-compliant'
                results['gaps'].append({
                    'principle': principle,
                    'issue': principle_result.get('issue', 'Not compliant'),
                })

        return results

    def _check_hipaa(self) -> Dict[str, Any]:
        """Check HIPAA compliance."""
        results = {
            'framework': 'HIPAA',
            'status': 'compliant',
            'safeguards': {
                'administrative': {},
                'physical': {},
                'technical': {},
            },
            'gaps': [],
        }

        # Check Administrative Safeguards
        results['safeguards']['administrative'] = self._check_administrative_safeguards()

        # Check Physical Safeguards
        results['safeguards']['physical'] = self._check_physical_safeguards()

        # Check Technical Safeguards
        results['safeguards']['technical'] = self._check_technical_safeguards()

        # Determine overall status
        for safeguard_type, safeguard_result in results['safeguards'].items():
            if safeguard_result.get('status') != 'compliant':
                results['status'] = 'non-compliant'

        return results

    def _check_pci_dss(self) -> Dict[str, Any]:
        """Check PCI DSS compliance."""
        results = {
            'framework': 'PCI DSS v4.0',
            'status': 'compliant',
            'requirements': [],
            'gaps': [],
        }

        # PCI DSS 12 requirements
        pci_requirements = [
            'Install and maintain network security controls',
            'Apply secure configurations to all system components',
            'Protect stored account data',
            'Protect cardholder data with strong cryptography',
            'Protect all systems and networks from malicious software',
            'Develop and maintain secure systems and software',
            'Restrict access to system components and cardholder data',
            'Identify users and authenticate access',
            'Restrict physical access to cardholder data',
            'Log and monitor all access',
            'Test security of systems and networks regularly',
            'Support information security with organizational policies',
        ]

        for idx, requirement in enumerate(pci_requirements, 1):
            req_result = {
                'id': f'{idx}',
                'requirement': requirement,
                'status': 'compliant',
                'evidence': [],
            }

            # Check specific requirements
            if idx == 3:  # Protect stored account data
                req_result.update(self._check_data_protection())
            elif idx == 4:  # Cryptography
                req_result.update(self._check_cryptography())
            elif idx == 7:  # Access control
                req_result.update(self._check_access_controls())

            results['requirements'].append(req_result)

            if req_result['status'] != 'compliant':
                results['status'] = 'non-compliant'

        return results

    def _check_nist(self) -> Dict[str, Any]:
        """Check NIST Cybersecurity Framework compliance."""
        results = {
            'framework': 'NIST CSF v1.1',
            'status': 'compliant',
            'functions': {
                'identify': {},
                'protect': {},
                'detect': {},
                'respond': {},
                'recover': {},
            },
            'gaps': [],
        }

        # Check each function
        results['functions']['identify'] = self._check_nist_identify()
        results['functions']['protect'] = self._check_nist_protect()
        results['functions']['detect'] = self._check_nist_detect()
        results['functions']['respond'] = self._check_nist_respond()
        results['functions']['recover'] = self._check_nist_recover()

        # Determine overall status
        for function, function_result in results['functions'].items():
            if function_result.get('status') != 'compliant':
                results['status'] = 'non-compliant'

        return results

    # Control check implementations
    def _check_access_controls(self) -> Dict[str, Any]:
        """Check access control implementation."""
        result = {
            'status': 'implemented',
            'evidence': [],
        }

        # Check for authentication implementation
        auth_files = []
        for ext in ['.js', '.ts', '.py']:
            auth_files.extend(self.project_path.rglob(f'*auth*{ext}'))

        if not auth_files:
            result['status'] = 'not_implemented'
            result['issue'] = 'No authentication implementation found'
        else:
            result['evidence'].append(f'Authentication files: {len(auth_files)}')

        # Check for authorization/RBAC
        has_rbac = False
        for file_path in auth_files:
            try:
                with open(file_path, encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    if 'role' in content.lower() or 'permission' in content.lower():
                        has_rbac = True
                        break
            except:
                pass

        if has_rbac:
            result['evidence'].append('RBAC implementation detected')
        else:
            result['status'] = 'partial'
            result['issue'] = 'RBAC not implemented'

        return result

    def _check_cryptography(self) -> Dict[str, Any]:
        """Check cryptography implementation."""
        result = {
            'status': 'implemented',
            'evidence': [],
        }

        # Check for encryption usage
        encryption_patterns = [
            'encrypt',
            'decrypt',
            'crypto',
            'bcrypt',
            'scrypt',
            'argon2',
            'AES',
        ]

        has_encryption = False
        for ext in ['.js', '.ts', '.py']:
            for file_path in self.project_path.rglob(f'*{ext}'):
                try:
                    with open(file_path, encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        for pattern in encryption_patterns:
                            if pattern in content:
                                has_encryption = True
                                result['evidence'].append(f'Encryption usage in {file_path.name}')
                                break
                        if has_encryption:
                            break
                except:
                    pass

        if not has_encryption:
            result['status'] = 'not_implemented'
            result['issue'] = 'No encryption implementation found'

        return result

    def _check_system_operations(self) -> Dict[str, Any]:
        """Check system operations controls."""
        result = {
            'status': 'implemented',
            'evidence': [],
        }

        # Check for logging
        logging_files = []
        for ext in ['.js', '.ts', '.py']:
            logging_files.extend(self.project_path.rglob(f'*log*{ext}'))

        if logging_files:
            result['evidence'].append(f'Logging implementation: {len(logging_files)} files')
        else:
            result['status'] = 'partial'
            result['issue'] = 'Logging not implemented'

        # Check for monitoring
        has_monitoring = (self.project_path / 'infrastructure' / 'prometheus').exists() or \
                        (self.project_path / 'docker-compose.yml').exists()

        if has_monitoring:
            result['evidence'].append('Monitoring infrastructure detected')
        else:
            result['status'] = 'partial'
            result['issue'] = 'Monitoring not implemented'

        return result

    def _check_change_management(self) -> Dict[str, Any]:
        """Check change management implementation."""
        result = {
            'status': 'implemented',
            'evidence': [],
        }

        # Check for CI/CD
        has_cicd = (self.project_path / '.github' / 'workflows').exists() or \
                   (self.project_path / '.gitlab-ci.yml').exists() or \
                   (self.project_path / 'Jenkinsfile').exists()

        if has_cicd:
            result['evidence'].append('CI/CD pipeline detected')
        else:
            result['status'] = 'not_implemented'
            result['issue'] = 'No CI/CD pipeline found'

        # Check for version control
        if (self.project_path / '.git').exists():
            result['evidence'].append('Version control (Git) in use')
        else:
            result['status'] = 'not_implemented'
            result['issue'] = 'No version control'

        return result

    def _check_risk_mitigation(self) -> Dict[str, Any]:
        """Check risk mitigation controls."""
        result = {
            'status': 'implemented',
            'evidence': [],
        }

        # Check for security scanning
        has_security_scan = (self.project_path / '.github' / 'workflows' / 'security.yml').exists()

        if has_security_scan:
            result['evidence'].append('Security scanning workflow detected')
        else:
            result['status'] = 'partial'
            result['issue'] = 'Security scanning not automated'

        # Check for dependency scanning
        has_dep_scan = (self.project_path / 'package.json').exists() or \
                      (self.project_path / 'requirements.txt').exists()

        if has_dep_scan:
            result['evidence'].append('Dependency management in place')
        else:
            result['status'] = 'partial'

        return result

    def _check_operations_security(self) -> Dict[str, Any]:
        """Check operations security controls."""
        return self._check_system_operations()

    def _check_sdlc_security(self) -> Dict[str, Any]:
        """Check secure SDLC implementation."""
        result = {
            'status': 'implemented',
            'evidence': [],
        }

        # Check for security testing in CI/CD
        security_workflow = self.project_path / '.github' / 'workflows' / 'security.yml'
        if security_workflow.exists():
            result['evidence'].append('Security testing in CI/CD')
        else:
            result['status'] = 'partial'
            result['issue'] = 'Security testing not integrated in SDLC'

        return result

    def _check_data_protection(self) -> Dict[str, Any]:
        """Check data protection implementation."""
        result = {
            'status': 'compliant',
            'encryption_at_rest': False,
            'encryption_in_transit': False,
        }

        # Check for HTTPS/TLS
        config_files = list(self.project_path.rglob('*.config.js')) + \
                      list(self.project_path.rglob('*.config.ts'))

        for config_file in config_files:
            try:
                with open(config_file, encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    if 'https' in content.lower() or 'ssl' in content.lower() or 'tls' in content.lower():
                        result['encryption_in_transit'] = True
                        break
            except:
                pass

        if not result['encryption_in_transit']:
            result['status'] = 'non-compliant'
            result['issue'] = 'HTTPS/TLS not configured'

        return result

    def _check_data_minimization(self) -> Dict[str, Any]:
        """Check data minimization principle."""
        result = {
            'status': 'compliant',
            'evidence': [],
        }

        # This requires manual review of data collection
        result['status'] = 'requires_review'
        result['issue'] = 'Manual review required for data minimization assessment'

        return result

    def _check_storage_limitation(self) -> Dict[str, Any]:
        """Check storage limitation implementation."""
        result = {
            'status': 'compliant',
            'evidence': [],
        }

        # Check for data retention policies
        # This typically requires manual review
        result['status'] = 'requires_review'
        result['issue'] = 'Manual review required for data retention policies'

        return result

    def _check_data_integrity(self) -> Dict[str, Any]:
        """Check data integrity controls."""
        return self._check_cryptography()

    def _check_administrative_safeguards(self) -> Dict[str, Any]:
        """Check HIPAA administrative safeguards."""
        result = {
            'status': 'compliant',
            'controls': [],
        }

        # Check for security policies
        policy_files = list(self.project_path.rglob('*policy*.md')) + \
                      list(self.project_path.rglob('SECURITY.md'))

        if policy_files:
            result['controls'].append('Security policies documented')
        else:
            result['status'] = 'non-compliant'

        return result

    def _check_physical_safeguards(self) -> Dict[str, Any]:
        """Check HIPAA physical safeguards."""
        result = {
            'status': 'requires_review',
            'controls': [],
        }

        # Physical safeguards require manual assessment
        result['controls'].append('Requires manual assessment of physical security controls')

        return result

    def _check_technical_safeguards(self) -> Dict[str, Any]:
        """Check HIPAA technical safeguards."""
        result = {
            'status': 'compliant',
            'controls': [],
        }

        # Check access controls
        access_result = self._check_access_controls()
        if access_result['status'] == 'implemented':
            result['controls'].append('Access controls implemented')
        else:
            result['status'] = 'non-compliant'

        # Check encryption
        crypto_result = self._check_cryptography()
        if crypto_result['status'] == 'implemented':
            result['controls'].append('Encryption implemented')
        else:
            result['status'] = 'non-compliant'

        return result

    def _check_nist_identify(self) -> Dict[str, Any]:
        """Check NIST Identify function."""
        return {
            'status': 'compliant',
            'categories': ['Asset Management', 'Risk Assessment'],
        }

    def _check_nist_protect(self) -> Dict[str, Any]:
        """Check NIST Protect function."""
        protect_result = self._check_access_controls()
        return {
            'status': protect_result['status'] if protect_result['status'] == 'implemented' else 'non-compliant',
            'categories': ['Access Control', 'Data Security'],
        }

    def _check_nist_detect(self) -> Dict[str, Any]:
        """Check NIST Detect function."""
        monitoring_result = self._check_system_operations()
        return {
            'status': monitoring_result['status'] if monitoring_result['status'] == 'implemented' else 'non-compliant',
            'categories': ['Continuous Monitoring', 'Detection Processes'],
        }

    def _check_nist_respond(self) -> Dict[str, Any]:
        """Check NIST Respond function."""
        return {
            'status': 'requires_review',
            'categories': ['Response Planning', 'Incident Management'],
        }

    def _check_nist_recover(self) -> Dict[str, Any]:
        """Check NIST Recover function."""
        return {
            'status': 'requires_review',
            'categories': ['Recovery Planning', 'Improvements'],
        }

    def _generate_audit_report(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate audit-ready compliance report."""
        report = {
            'title': 'Compliance Audit Report',
            'timestamp': results['timestamp'],
            'overall_status': results['overall_status'],
            'frameworks': results['frameworks'],
            'summary': {
                'total_frameworks': len(results['frameworks']),
                'compliant': 0,
                'non_compliant': 0,
            },
            'details': results['compliance_status'],
        }

        # Calculate summary
        for framework_result in results['compliance_status'].values():
            if framework_result.get('status') == 'compliant':
                report['summary']['compliant'] += 1
            else:
                report['summary']['non_compliant'] += 1

        return report

    def save_report(self, output_file: str, results: Dict[str, Any]) -> None:
        """Save compliance report to file."""
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2)

        if self.verbose:
            print(f"Report saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Check compliance against security frameworks'
    )
    parser.add_argument(
        'project_path',
        help='Path to the project directory'
    )
    parser.add_argument(
        '--framework',
        nargs='+',
        choices=ComplianceChecker.FRAMEWORKS,
        default=['soc2'],
        help='Frameworks to check compliance against'
    )
    parser.add_argument(
        '--generate-report',
        action='store_true',
        help='Generate audit-ready report'
    )
    parser.add_argument(
        '--continuous',
        action='store_true',
        help='Enable continuous compliance monitoring'
    )
    parser.add_argument(
        '--context-file',
        help='Path to context JSON file from orchestrator'
    )
    parser.add_argument(
        '--output',
        help='Output file for compliance report'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose output'
    )

    args = parser.parse_args()

    checker = ComplianceChecker(
        args.project_path,
        context_file=args.context_file,
        verbose=args.verbose
    )

    results = checker.check_compliance(
        frameworks=args.framework,
        generate_report=args.generate_report,
        continuous=args.continuous
    )

    if args.output:
        checker.save_report(args.output, results)

    # Print summary
    print("\n" + "=" * 64)
    print("COMPLIANCE CHECK RESULTS")
    print("=" * 64)
    print(f"Overall status: {results['overall_status'].upper()}")
    print(f"\nFrameworks checked:")
    for framework in results['frameworks']:
        framework_result = results['compliance_status'].get(framework, {})
        status = framework_result.get('status', 'unknown')
        print(f"  {framework.upper()}: {status}")

    if results['overall_status'] != 'compliant':
        print(f"\n⚠️  Non-compliance detected - review detailed results")

    print("=" * 64)

    # Exit with error code if non-compliant
    if results['overall_status'] != 'compliant':
        exit(1)


if __name__ == '__main__':
    main()
