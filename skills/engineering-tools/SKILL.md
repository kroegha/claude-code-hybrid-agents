---
name: engineering-tools
description: Consolidated automation tools for the engineering team agents. Provides Python scripts for architecture diagrams, API scaffolding, component generation, infrastructure setup, testing, and security scanning. Invoked by specialist agents for automation tasks.
allowed-tools: Read, Write, Edit, Bash, Glob, Grep
---

# Engineering Tools

Consolidated Python automation scripts for the engineering team agents. These tools are invoked by specialist agents to automate common development tasks.

## Script Categories

### Architecture Tools (`scripts/architecture/`)

| Script | Purpose |
|--------|---------|
| `diagram_generator.py` | Generate C4 model diagrams (Context, Container, Component, Code) |
| `project_architect.py` | System design analysis and tech stack recommendations |
| `dependency_analyzer.py` | Analyze dependencies, detect circular refs, coupling metrics |

```bash
# Generate C4 diagrams
python scripts/architecture/diagram_generator.py <path> --type c4-full

# Analyze project architecture
python scripts/architecture/project_architect.py <path> --analyze --use-latest

# Analyze dependencies
python scripts/architecture/dependency_analyzer.py <path> --check-circular
```

### Backend Tools (`scripts/backend/`)

| Script | Purpose |
|--------|---------|
| `api_scaffolder.py` | Generate REST/GraphQL APIs with authentication |
| `database_migration_tool.py` | Schema design, migrations, query optimization |
| `api_load_tester.py` | Performance testing and security scanning |

```bash
# Scaffold REST API
python scripts/backend/api_scaffolder.py <path> --type rest --framework express --database postgres

# Generate database schema
python scripts/backend/database_migration_tool.py <path> --generate-schema

# Load test API
python scripts/backend/api_load_tester.py <url> --duration 60s --users 100
```

### Frontend Tools (`scripts/frontend/`)

| Script | Purpose |
|--------|---------|
| `component_generator.py` | Generate React components with tests and Storybook |
| `bundle_analyzer.py` | Analyze bundle size and Core Web Vitals |
| `frontend_scaffolder.py` | Scaffold Next.js applications |

```bash
# Generate React component
python scripts/frontend/component_generator.py <path> --name Button --with-tests

# Analyze bundle
python scripts/frontend/bundle_analyzer.py <path> --analyze --web-vitals

# Scaffold Next.js app
python scripts/frontend/frontend_scaffolder.py <path> --framework nextjs --auth nextauth
```

### Full-Stack Tools (`scripts/fullstack/`)

| Script | Purpose |
|--------|---------|
| `fullstack_feature_generator.py` | Generate complete features across all layers |
| `api_integration_tester.py` | Test API contracts and integration points |
| `fullstack_scaffolder.py` | Set up monorepo with Turborepo |

```bash
# Generate full-stack feature
python scripts/fullstack/fullstack_feature_generator.py <path> --feature users --type crud

# Test API integration
python scripts/fullstack/api_integration_tester.py <path> --test-contracts

# Scaffold monorepo
python scripts/fullstack/fullstack_scaffolder.py <path> --monorepo turborepo
```

### DevOps Tools (`scripts/devops/`)

| Script | Purpose |
|--------|---------|
| `infrastructure_generator.py` | Generate Docker, Kubernetes, Terraform configs |
| `ci_cd_generator.py` | Generate CI/CD pipelines (GitHub Actions, GitLab CI) |
| `deployment_manager.py` | Manage deployments with rollout strategies |

```bash
# Generate Docker infrastructure
python scripts/devops/infrastructure_generator.py <path> --type docker

# Generate CI/CD pipeline
python scripts/devops/ci_cd_generator.py <path> --platform github-actions

# Deploy to staging
python scripts/devops/deployment_manager.py <path> --action deploy --environment staging
```

### QA Tools (`scripts/qa/`)

| Script | Purpose |
|--------|---------|
| `test_strategy_generator.py` | Generate comprehensive test strategies |
| `e2e_test_generator.py` | Generate Playwright E2E tests |
| `quality_analyzer.py` | Analyze code quality, coverage, accessibility |

```bash
# Generate test strategy
python scripts/qa/test_strategy_generator.py <path> --analyze

# Generate E2E tests
python scripts/qa/e2e_test_generator.py <path> --feature users --with-pom

# Analyze quality
python scripts/qa/quality_analyzer.py <path> --analyze-all --check-gates
```

### SecOps Tools (`scripts/secops/`)

| Script | Purpose |
|--------|---------|
| `security_scanner.py` | Comprehensive security scanning (SAST, DAST, dependencies) |
| `compliance_checker.py` | Validate compliance (SOC2, GDPR, HIPAA) |
| `vulnerability_manager.py` | Track and remediate vulnerabilities |

```bash
# Run security scan
python scripts/secops/security_scanner.py <path> --scan-type all --severity critical,high

# Check compliance
python scripts/secops/compliance_checker.py <path> --framework soc2,gdpr

# Manage vulnerabilities
python scripts/secops/vulnerability_manager.py <path> --action scan --auto-remediate
```

### Security Tools (`scripts/security/`)

| Script | Purpose |
|--------|---------|
| `security_architect.py` | Design security architecture with threat modeling (STRIDE) |
| `penetration_tester.py` | OWASP Top 10 testing, injection, auth bypass testing |
| `secure_code_generator.py` | Generate secure authentication, validation, crypto code |

```bash
# Design security architecture
python scripts/security/security_architect.py <path> --feature authentication --threat-model

# Perform penetration testing
python scripts/security/penetration_tester.py <path> --target http://localhost:3000 --owasp-top-10

# Generate secure code
python scripts/security/secure_code_generator.py <path> --feature authentication --framework nestjs
```

## Common Options

All scripts support these common options:

| Option | Description |
|--------|-------------|
| `--context-file` | Path to context JSON file for orchestrator integration |
| `--json` | Output results in JSON format |
| `--output` | Output file path |
| `--use-latest` | Fetch latest patterns via Context7 |
| `--verbose` | Enable verbose logging |
| `--help` | Show help message |

## Orchestrator Integration

When invoked by `engineering-orchestrator`, scripts read context from and write output to:

```
.claude/context/
├── engineering-context.json    # Master context (input)
├── architecture-output.json    # Architecture agent output
├── backend-output.json         # Backend agent output
├── frontend-output.json        # Frontend agent output
├── fullstack-output.json       # Full-stack agent output
├── devops-output.json          # DevOps agent output
├── qa-output.json              # QA agent output
├── secops-output.json          # SecOps agent output
└── security-output.json        # Security agent output
```

## Context7 Integration

Scripts can fetch latest LTS versions and best practices via Context7:

```bash
# Fetch latest React patterns
python scripts/frontend/component_generator.py <path> --use-latest-patterns

# Get latest tech stack recommendations
python scripts/architecture/project_architect.py <path> --recommend-stack --use-latest
```

## Script Development

When creating new scripts, follow these patterns:

1. Accept `--context-file` for orchestrator integration
2. Support `--json` output for structured data
3. Write outputs to `.claude/context/<agent>-output.json`
4. Include `--help` documentation
5. Handle errors gracefully with meaningful messages

## Version Information

**Skill Version**: 1.0.0
**Context7 Integration**: Enabled
**Orchestrator Compatible**: Yes
**Last Updated**: 2025-11-25
