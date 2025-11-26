# Security Audit Workflow

Execute a comprehensive security audit using the engineering team agents.

## Workflow Steps

1. **Security Scanning** (senior-secops)
   - SAST (Static Application Security Testing)
   - DAST (Dynamic Application Security Testing)
   - Dependency vulnerability scanning
   - Container security scanning
   - Secrets detection

2. **Compliance Validation** (senior-secops)
   - SOC 2 compliance check
   - GDPR compliance check
   - HIPAA compliance check (if applicable)
   - PCI DSS compliance check (if applicable)

3. **Quality Review** (senior-qa)
   - Security test coverage validation
   - Integration security testing
   - Performance impact assessment

4. **Architecture Review** (senior-architect)
   - Security architecture assessment
   - Remediation recommendations
   - Defense-in-depth validation

5. **Remediation Planning** (senior-secops)
   - Vulnerability prioritization
   - Remediation plan creation
   - Timeline and SLA assignment

6. **Infrastructure Hardening** (senior-devops)
   - Security configuration updates
   - Network policy implementation
   - Secrets management review

## Deliverables

- Security scan report (all findings with severity)
- Compliance status report (by framework)
- Remediation plan (prioritized with SLAs)
- Architecture recommendations
- Hardening checklist

## Usage

When this command is invoked:

1. Specify target application/repository
2. Select compliance frameworks to validate
3. Define severity threshold for blocking
4. Orchestrator executes full audit workflow
5. Review and approve remediation plan

## Required Information

Please provide:
- Application/repository path
- Compliance frameworks required (SOC2, GDPR, HIPAA, etc.)
- Critical severity SLA (hours)
- High severity SLA (days)
- Current security baseline (if available)

---

**Orchestrator**: Begin by invoking the `senior-secops` agent for initial security scanning, then coordinate remaining specialists based on findings.
