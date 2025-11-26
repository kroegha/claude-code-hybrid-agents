# New Feature Workflow

Execute the complete feature development workflow using the engineering team agents.

## Workflow Steps

1. **Architecture Design** (senior-architect)
   - Design system architecture for the feature
   - Select appropriate tech stack
   - Create C4 diagrams
   - Document decisions in ADR

2. **Security Review** (senior-secops)
   - Threat modeling
   - Security requirements definition
   - Compliance validation

3. **Backend Implementation** (senior-backend)
   - API endpoint development
   - Database schema design
   - Authentication/authorization setup

4. **Frontend Implementation** (senior-frontend)
   - React component development
   - API integration
   - Accessibility implementation

5. **Quality Assurance** (senior-qa)
   - Test strategy development
   - E2E test implementation
   - Quality gate validation

6. **Deployment Setup** (senior-devops)
   - CI/CD pipeline configuration
   - Infrastructure setup
   - Deployment strategy

## Usage

When this command is invoked, the orchestrator will:

1. Gather feature requirements from the user
2. Initialize engineering context
3. Execute workflow steps in order
4. Pass context between agents
5. Verify quality gates at each step
6. Deliver complete, tested, deployable feature

## Required Information

Please provide:
- Feature name and description
- User stories or requirements
- Non-functional requirements (performance, security)
- Target deployment environment
- Timeline constraints (if any)

---

**Orchestrator**: Begin by invoking the `engineering-orchestrator` agent with the feature requirements. The orchestrator will coordinate the remaining specialists.
