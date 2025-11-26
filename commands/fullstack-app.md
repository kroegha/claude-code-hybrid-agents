# Full-Stack Application Workflow

Execute the complete full-stack application development workflow using the engineering team agents.

## Workflow Steps

1. **Architecture Design** (senior-architect)
   - System architecture design
   - Tech stack selection
   - C4 model diagrams
   - Architecture Decision Records (ADRs)
   - API contract definition

2. **Security Planning** (senior-secops)
   - Threat modeling
   - Security requirements
   - Compliance framework selection
   - Authentication/authorization strategy

3. **Full-Stack Implementation** (senior-fullstack)
   - Monorepo setup (Turborepo)
   - Backend API development
   - Frontend application development
   - Database schema and migrations
   - Shared types and utilities
   - Real-time features (if required)

4. **Quality Assurance** (senior-qa)
   - Test strategy development
   - Unit test implementation
   - Integration test implementation
   - E2E test implementation
   - Accessibility validation
   - Performance testing

5. **Infrastructure Setup** (senior-devops)
   - Docker containerization
   - Kubernetes manifests
   - CI/CD pipeline (GitHub Actions)
   - Environment configuration
   - Monitoring setup

6. **Security Validation** (senior-secops)
   - Security scanning
   - Compliance validation
   - Vulnerability remediation
   - Security hardening

## Deliverables

- Complete monorepo application
- Architecture documentation with C4 diagrams
- API documentation (OpenAPI/GraphQL schema)
- Comprehensive test suite
- CI/CD pipeline
- Docker and Kubernetes configurations
- Security and compliance reports

## Project Structure

```
my-fullstack-app/
├── apps/
│   ├── frontend/          # Next.js application
│   └── backend/           # Node.js API
├── packages/
│   ├── shared/            # Shared types, validation
│   ├── ui/                # Shared UI components
│   └── config/            # Shared configurations
├── infrastructure/
│   ├── docker/            # Dockerfiles
│   ├── kubernetes/        # K8s manifests
│   └── terraform/         # IaC (optional)
├── .github/workflows/     # CI/CD pipelines
├── docs/
│   ├── architecture/      # C4 diagrams, ADRs
│   └── api/               # API documentation
└── tests/
    ├── e2e/               # E2E tests
    └── integration/       # Integration tests
```

## Usage

When this command is invoked:

1. Provide application requirements
2. Specify tech preferences (if any)
3. Define compliance requirements
4. Orchestrator executes full workflow
5. Receive complete, deployable application

## Required Information

Please provide:
- Application name and description
- Core features/user stories
- Tech preferences (or "recommend")
- Authentication requirements
- Real-time requirements (WebSocket, SSE)
- Target cloud platform (AWS, GCP, Azure)
- Compliance requirements (SOC2, GDPR, etc.)

---

**Orchestrator**: Begin by invoking `senior-architect` for system design, then coordinate the full development lifecycle through all specialist agents.
