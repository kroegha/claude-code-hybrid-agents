# Context Protocol

This directory contains context files for agent coordination and communication.

## Files

| File | Purpose |
|------|---------|
| `engineering-context.json` | Master context file with project requirements and preferences |
| `architecture-output.json` | Output from senior-architect agent |
| `backend-output.json` | Output from senior-backend agent |
| `frontend-output.json` | Output from senior-frontend agent |
| `fullstack-output.json` | Output from senior-fullstack agent |
| `devops-output.json` | Output from senior-devops agent |
| `qa-output.json` | Output from senior-qa agent |
| `security-output.json` | Output from senior-security agent |
| `secops-output.json` | Output from senior-secops agent |

## Context Flow

```
┌─────────────────────────────────────────────────────────────┐
│                engineering-context.json                      │
│                  (Master Context)                           │
└─────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              engineering-orchestrator                        │
│         Reads master context, coordinates agents             │
└─────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              architecture-output.json                        │
│         (System design, tech stack, C4 diagrams)            │
└─────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│               security-output.json                           │
│    (Threat model, security architecture, auth design)       │
└─────────────────────────────────────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        ▼                  ▼                  ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   backend    │  │  frontend    │  │  fullstack   │
│   output     │  │   output     │  │   output     │
└──────────────┘  └──────────────┘  └──────────────┘
        │                  │                  │
        └──────────────────┼──────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    qa-output.json                            │
│              (Tests all implementations)                     │
└─────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                  devops-output.json                          │
│           (Infrastructure & deployment)                      │
└─────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                  secops-output.json                          │
│        (Security scanning & compliance validation)          │
└─────────────────────────────────────────────────────────────┘
```

## Agent Dependencies

| Agent | Reads From | Writes To |
|-------|------------|-----------|
| `senior-architect` | `engineering-context.json` | `architecture-output.json` |
| `senior-security` | `architecture-output.json` | `security-output.json` |
| `senior-backend` | `architecture-output.json`, `security-output.json` | `backend-output.json` |
| `senior-frontend` | `architecture-output.json`, `backend-output.json` | `frontend-output.json` |
| `senior-fullstack` | `architecture-output.json`, `security-output.json` | `fullstack-output.json` |
| `senior-qa` | `backend-output.json`, `frontend-output.json` | `qa-output.json` |
| `senior-devops` | `fullstack-output.json`, `qa-output.json` | `devops-output.json` |
| `senior-secops` | `devops-output.json`, `security-output.json` | `secops-output.json` |

## Usage

### Writing Output (Agent)

Each agent writes its output to its corresponding file:

```python
import json
from datetime import datetime

output = {
    "agent": "senior-backend",
    "timestamp": datetime.utcnow().isoformat() + "Z",
    "status": "success",
    "api_endpoints": [...],
    "database_schema": {...},
    "next_recommended": ["senior-frontend", "senior-qa"]
}

with open(".claude/context/backend-output.json", "w") as f:
    json.dump(output, f, indent=2)
```

### Reading Context (Agent)

Agents read relevant context files before starting work:

```python
import json

# Read master context
with open(".claude/context/engineering-context.json") as f:
    master_context = json.load(f)

# Read upstream agent output
with open(".claude/context/architecture-output.json") as f:
    arch_context = json.load(f)

# Read security requirements
with open(".claude/context/security-output.json") as f:
    security_context = json.load(f)
```

### Orchestrator Usage

The orchestrator manages the context lifecycle:

1. Creates/updates `engineering-context.json` with requirements
2. Invokes agents in dependency order
3. Passes relevant context files to each agent
4. Verifies outputs before proceeding to next agent
5. Aggregates final outputs for delivery

## Output Schema

Each agent output should include:

```json
{
  "agent": "agent-name",
  "timestamp": "ISO-8601 timestamp",
  "status": "success|failed|partial",
  "outputs": {
    // Agent-specific outputs
  },
  "metrics": {
    // Relevant metrics (coverage, performance, etc.)
  },
  "dependencies_read": ["architecture-output.json", "security-output.json"],
  "next_recommended": ["agent-1", "agent-2"],
  "notes": "Any important observations"
}
```

## Context Handover Examples

### Architecture → Security
```json
// architecture-output.json provides:
{
  "tech_stack": { "backend": "Node.js", "database": "PostgreSQL" },
  "api_contracts": { "format": "rest", "authentication": "required" }
}

// security-output.json consumes and adds:
{
  "threat_model": { "stride_threats": [...] },
  "authentication": { "mechanism": "JWT + OAuth 2.0", "mfa_required": true },
  "encryption": { "at_rest": "AES-256-GCM", "in_transit": "TLS 1.3" }
}
```

### Security → Backend
```json
// security-output.json provides:
{
  "authentication": { "mechanism": "JWT", "token_expiry": "15m" },
  "authorization": { "model": "RBAC", "roles": ["admin", "user"] },
  "input_validation": { "framework": "zod", "strict": true }
}

// backend-output.json implements:
{
  "api_endpoints": [...],
  "auth_middleware": "src/middleware/auth.ts",
  "security_headers": "helmet.js configured"
}
```

### Backend → Frontend
```json
// backend-output.json provides:
{
  "api_endpoints": [
    { "path": "/api/users", "method": "GET", "response_type": "User[]" }
  ],
  "api_documentation": { "openapi_spec": "docs/api-spec.yaml" }
}

// frontend-output.json implements:
{
  "api_integration": {
    "client": "src/lib/api/client.ts",
    "hooks": ["useUsers", "useCreateUser"]
  }
}
```
