# Engineering Team Agents - Hybrid Agent Architecture

A sophisticated multi-agent engineering team for Claude Code that combines **Agents** (specialist AI personas), **Skills** (automation tooling), and a **Context Protocol** (inter-agent communication) to deliver production-ready software.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Agents](#agents)
- [Skills](#skills)
- [Context Protocol](#context-protocol)
- [Slash Commands](#slash-commands)
- [Deployment](#deployment)
- [Usage Examples](#usage-examples)
- [Best Practices](#best-practices)

---

## Overview

This hybrid architecture addresses a key limitation of traditional AI assistants: **context fragmentation** in complex engineering tasks. By decomposing work across specialized agents that communicate through a structured context protocol, we achieve:

- **Separation of Concerns**: Each agent focuses on its domain expertise
- **Scalable Workflows**: Orchestrator coordinates multi-step engineering processes
- **Persistent Context**: JSON-based context files enable reliable handover between agents
- **Automation Integration**: Python scripts provide repeatable tooling
- **Quality Gates**: Built-in checkpoints ensure deliverable quality

### The Hybrid Approach

| Component | Purpose | Location |
|-----------|---------|----------|
| **Agents** | Specialist AI personas with domain expertise | `.claude/agents/` |
| **Skills** | Python automation scripts for repeatable tasks | `.claude/skills/` |
| **Context** | JSON files for inter-agent communication | `.claude/context/` |
| **Commands** | Slash commands for common workflows | `.claude/commands/` |

---

## Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Request                             │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                  engineering-orchestrator                        │
│                                                                  │
│  • Analyzes task requirements                                   │
│  • Determines required specialists                              │
│  • Coordinates workflow execution                               │
│  • Manages context handover                                     │
│  • Validates quality gates                                      │
└─────────────────────────────────────────────────────────────────┘
                                │
        ┌───────────────────────┼───────────────────────┐
        ▼                       ▼                       ▼
┌──────────────┐       ┌──────────────┐       ┌──────────────┐
│   Agents     │       │    Skills    │       │   Context    │
│              │       │              │       │              │
│ • architect  │  ───▶ │ • scripts/   │  ───▶ │ • *.json     │
│ • backend    │       │   automation │       │   handover   │
│ • frontend   │       │   tooling    │       │   files      │
│ • security   │       │              │       │              │
│ • ...        │       │              │       │              │
└──────────────┘       └──────────────┘       └──────────────┘
```

### Directory Structure

```
.claude/
├── agents/                           # Specialist agent definitions
│   ├── engineering-orchestrator.md   # Master workflow coordinator
│   ├── senior-architect.md           # System design specialist
│   ├── senior-backend.md             # API/database specialist
│   ├── senior-frontend.md            # UI/UX specialist
│   ├── senior-fullstack.md           # End-to-end specialist
│   ├── senior-devops.md              # Infrastructure specialist
│   ├── senior-qa.md                  # Quality assurance specialist
│   ├── senior-security.md            # Security architecture specialist
│   └── senior-secops.md              # Security operations specialist
│
├── skills/                           # Automation tooling
│   └── engineering-tools/
│       ├── SKILL.md                  # Skill documentation
│       └── scripts/
│           ├── architecture/         # C4 diagrams, dependency analysis
│           ├── backend/              # API scaffolding, database tools
│           ├── frontend/             # Component generation, bundle analysis
│           ├── fullstack/            # Feature generation, monorepo setup
│           ├── devops/               # Infrastructure, CI/CD generation
│           ├── qa/                   # Test generation, quality analysis
│           ├── security/             # Threat modeling, secure code gen
│           └── secops/               # Security scanning, compliance
│
├── commands/                         # Slash command workflows
│   ├── new-feature.md                # Feature development workflow
│   ├── security-audit.md             # Security assessment workflow
│   ├── deploy.md                     # Deployment workflow
│   └── fullstack-app.md              # Full application workflow
│
└── context/                          # Inter-agent communication
    ├── README.md                     # Context protocol documentation
    ├── engineering-context.json      # Master context template
    ├── architecture-output.json      # (generated) Architecture decisions
    ├── security-output.json          # (generated) Security requirements
    ├── backend-output.json           # (generated) API implementation
    ├── frontend-output.json          # (generated) UI implementation
    ├── fullstack-output.json         # (generated) Full-stack implementation
    ├── qa-output.json                # (generated) Test results
    ├── devops-output.json            # (generated) Infrastructure config
    └── secops-output.json            # (generated) Security validation
```

---

## Agents

### Agent Definition Format

Each agent is a Markdown file with YAML frontmatter:

```markdown
---
name: agent-name
description: When and why to invoke this agent
tools: Read, Write, Edit, Bash, Glob, Grep
model: sonnet
---

System prompt and instructions for the agent...
```

### Available Agents

| Agent | Expertise | Key Outputs |
|-------|-----------|-------------|
| **engineering-orchestrator** | Workflow coordination, task decomposition | Workflow plans, quality verification |
| **senior-architect** | System design, C4 diagrams, tech decisions | ADRs, architecture diagrams, tech stack |
| **senior-backend** | REST/GraphQL APIs, database design, auth | API endpoints, Prisma schema, middleware |
| **senior-frontend** | React/Next.js, accessibility, performance | Components, routes, Core Web Vitals |
| **senior-fullstack** | Monorepo setup, end-to-end features | Turborepo config, shared types, features |
| **senior-devops** | Docker, Kubernetes, CI/CD, deployment | Dockerfiles, K8s manifests, GitHub Actions |
| **senior-qa** | Test strategy, Playwright E2E, coverage | Test suites, quality gates, reports |
| **senior-security** | Threat modeling, penetration testing | STRIDE analysis, secure code, pentest reports |
| **senior-secops** | Vulnerability scanning, compliance | SAST/DAST reports, SOC2/GDPR compliance |

### Agent Invocation

Agents can be invoked in several ways:

```bash
# Direct invocation
> Use the senior-architect agent to design the system architecture

# Via orchestrator
> Use the engineering-orchestrator to implement user authentication

# Via slash command
> /new-feature
```

---

## Skills

### Skill Definition Format

Skills provide automation tooling that agents can invoke:

```markdown
---
name: skill-name
description: What this skill provides
allowed-tools: Read, Write, Edit, Bash, Glob, Grep
---

Documentation and usage instructions...
```

### Engineering Tools Skill

The consolidated `engineering-tools` skill provides Python scripts for automation:

| Category | Scripts | Purpose |
|----------|---------|---------|
| **architecture/** | `diagram_generator.py`, `project_architect.py`, `dependency_analyzer.py` | C4 diagrams, tech decisions, coupling analysis |
| **backend/** | `api_scaffolder.py`, `database_migration_tool.py`, `api_load_tester.py` | REST/GraphQL APIs, Prisma schemas, performance testing |
| **frontend/** | `component_generator.py`, `bundle_analyzer.py`, `frontend_scaffolder.py` | React components, Core Web Vitals, Next.js setup |
| **fullstack/** | `fullstack_feature_generator.py`, `api_integration_tester.py`, `fullstack_scaffolder.py` | CRUD features, contract testing, monorepo setup |
| **devops/** | `infrastructure_generator.py`, `ci_cd_generator.py`, `deployment_manager.py` | Docker/K8s configs, GitHub Actions, deployments |
| **qa/** | `test_strategy_generator.py`, `e2e_test_generator.py`, `quality_analyzer.py` | Test plans, Playwright tests, quality gates |
| **security/** | `security_architect.py`, `penetration_tester.py`, `secure_code_generator.py` | STRIDE modeling, OWASP testing, secure implementations |
| **secops/** | `security_scanner.py`, `compliance_checker.py`, `vulnerability_manager.py` | SAST/DAST, SOC2/GDPR checks, CVE tracking |

### Script Usage

All scripts support common options:

```bash
# Basic usage
python scripts/backend/api_scaffolder.py ./my-app --type rest --framework express

# With orchestrator context
python scripts/backend/api_scaffolder.py ./my-app \
  --context-file .claude/context/architecture-output.json \
  --json \
  --output .claude/context/backend-output.json
```

---

## Context Protocol

### Purpose

The context protocol enables **reliable handover** between agents. Each agent:

1. **Reads** context from upstream agents
2. **Processes** the task using that context
3. **Writes** output context for downstream agents

### Context Flow

```
engineering-context.json (Master)
        │
        ▼
architecture-output.json
        │
        ▼
security-output.json
        │
   ┌────┴────┐
   ▼         ▼
backend   fullstack
   │         │
   ▼         │
frontend     │
   │         │
   └────┬────┘
        ▼
qa-output.json
        │
        ▼
devops-output.json
        │
        ▼
secops-output.json
```

### Agent Dependencies

| Agent | Reads | Writes |
|-------|-------|--------|
| senior-architect | `engineering-context.json` | `architecture-output.json` |
| senior-security | `architecture-output.json` | `security-output.json` |
| senior-backend | `architecture-output.json`, `security-output.json` | `backend-output.json` |
| senior-frontend | `architecture-output.json`, `backend-output.json` | `frontend-output.json` |
| senior-fullstack | `architecture-output.json`, `security-output.json` | `fullstack-output.json` |
| senior-qa | `backend-output.json`, `frontend-output.json` | `qa-output.json` |
| senior-devops | `fullstack-output.json`, `qa-output.json` | `devops-output.json` |
| senior-secops | `security-output.json`, `devops-output.json` | `secops-output.json` |

### Output Schema

Each agent output follows this schema:

```json
{
  "agent": "senior-backend",
  "timestamp": "2025-11-25T10:30:00Z",
  "status": "success",
  "outputs": {
    "api_endpoints": [...],
    "database_schema": {...}
  },
  "metrics": {
    "endpoints_created": 15,
    "test_coverage": 85
  },
  "dependencies_read": ["architecture-output.json", "security-output.json"],
  "next_recommended": ["senior-frontend", "senior-qa"],
  "notes": "Implemented JWT authentication as per security requirements"
}
```

---

## Slash Commands

### Available Commands

| Command | Description | Workflow |
|---------|-------------|----------|
| `/new-feature` | Implement a new feature | architect → security → backend → frontend → qa → devops → secops |
| `/security-audit` | Security assessment | security → secops → qa → architect → devops |
| `/deploy` | Deploy to environment | qa → secops → devops (with rollback) |
| `/fullstack-app` | Create complete application | architect → security → fullstack → qa → devops → secops |

### Command Format

Commands are Markdown files that define workflows:

```markdown
# New Feature Workflow

Execute the complete feature development workflow...

## Workflow Steps

1. **Architecture Design** (senior-architect)
   - Design system architecture
   - Select tech stack
   - Create C4 diagrams

2. **Security Planning** (senior-security)
   - Threat modeling
   - Security requirements

...
```

---

## Deployment

### Prerequisites

- Claude Code CLI installed
- Python 3.10+
- Node.js 22 LTS (for frontend/fullstack projects)

### Installation

1. **Copy the `.claude` directory to your project:**

```bash
# From this repository
cp -r .claude /path/to/your-project/

# Or clone and copy
git clone <repo-url>
cp -r AI-Agents/New/.claude /path/to/your-project/
```

2. **Verify the structure:**

```bash
ls -la /path/to/your-project/.claude/
# Should show: agents/ skills/ commands/ context/
```

3. **Initialize context (optional):**

```bash
# Create master context with your project requirements
cp .claude/context/engineering-context.json .claude/context/engineering-context.json
# Edit with your project details
```

### Configuration

#### Agent Model Selection

Agents default to `sonnet` but can be changed:

```yaml
# In agent file frontmatter
model: opus    # For complex tasks
model: sonnet  # Default, balanced
model: haiku   # For simple tasks
```

#### Tool Permissions

Agents specify allowed tools:

```yaml
tools: Read, Write, Edit, Bash, Glob, Grep
```

Add `Task` for agents that can invoke other agents.

---

## Usage Examples

### Example 1: Implement User Authentication

```bash
> Use the engineering-orchestrator to implement user authentication with JWT and OAuth2

# Orchestrator will:
# 1. Invoke senior-architect for auth design
# 2. Invoke senior-security for threat model
# 3. Invoke senior-backend for API implementation
# 4. Invoke senior-frontend for login UI
# 5. Invoke senior-qa for auth tests
# 6. Invoke senior-devops for deployment
```

### Example 2: Security Audit

```bash
> /security-audit

# Provide when prompted:
# - Application path: ./my-app
# - Compliance frameworks: SOC2, GDPR
# - Severity threshold: high
```

### Example 3: Direct Agent Usage

```bash
# Just need backend work?
> Use the senior-backend agent to create a REST API for user management

# Just need tests?
> Use the senior-qa agent to create E2E tests for the checkout flow
```

### Example 4: Using Scripts Directly

```bash
# Generate C4 architecture diagrams
python .claude/skills/engineering-tools/scripts/architecture/diagram_generator.py \
  ./my-app --type c4-full --output docs/architecture/

# Run security scan
python .claude/skills/engineering-tools/scripts/secops/security_scanner.py \
  ./my-app --scan-type all --severity critical,high
```

---

## Best Practices

### 1. Start with the Orchestrator

For complex tasks, always start with the orchestrator:

```bash
> Use the engineering-orchestrator to [describe your goal]
```

The orchestrator will determine which specialists to involve and in what order.

### 2. Provide Clear Context

When invoking agents directly, provide relevant context:

```bash
> Use the senior-backend agent to implement the user API.
> The architecture uses PostgreSQL with Prisma ORM.
> Authentication should use JWT with 15-minute expiry.
> Rate limiting required at 100 requests/minute.
```

### 3. Check Context Files

After each agent completes, verify context was written:

```bash
cat .claude/context/backend-output.json | jq '.status'
```

### 4. Use Quality Gates

The orchestrator enforces quality gates. Ensure:

- Tests pass before deployment
- Security scans show no critical vulnerabilities
- Coverage meets thresholds (80% unit, 70% integration)

### 5. Leverage Automation Scripts

For repeatable tasks, use the Python scripts:

```bash
# Instead of manually writing components
python scripts/frontend/component_generator.py ./app --name UserCard --with-tests

# Instead of manually writing tests
python scripts/qa/e2e_test_generator.py ./app --feature checkout --with-pom
```

---

## Troubleshooting

### Agent Not Found

Ensure the `.claude/agents/` directory exists and contains the agent files:

```bash
ls .claude/agents/
```

### Context Handover Failed

Check that upstream agents wrote their output:

```bash
ls -la .claude/context/
cat .claude/context/<agent>-output.json
```

### Script Errors

Ensure Python dependencies are available:

```bash
pip install -r requirements.txt  # If provided
python --version  # Should be 3.10+
```

---

## Contributing

To add a new agent:

1. Create `.claude/agents/new-agent.md` with proper frontmatter
2. Add context integration (reading/writing)
3. Add to orchestrator's available specialists
4. Update context README with dependencies
5. Create any supporting scripts in `.claude/skills/engineering-tools/scripts/`

---

## License

MIT License - See LICENSE file for details.

---

## Version

**Version**: 1.0.0
**Last Updated**: 2025-11-25
**Compatible With**: Claude Code CLI
