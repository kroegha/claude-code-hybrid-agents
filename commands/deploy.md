# Deployment Workflow

Execute the deployment workflow using the engineering team agents.

## Workflow Steps

1. **Pre-Deployment Validation** (senior-qa)
   - Run full test suite
   - Verify quality gates pass
   - Check coverage thresholds
   - Validate accessibility compliance

2. **Security Validation** (senior-secops)
   - Security scan (critical/high blocking)
   - Dependency vulnerability check
   - Container image scan
   - Secrets validation

3. **Infrastructure Preparation** (senior-devops)
   - Infrastructure validation
   - Environment configuration
   - Secrets deployment
   - Database migration preparation

4. **Deployment Execution** (senior-devops)
   - Execute deployment strategy (rolling/blue-green/canary)
   - Monitor deployment progress
   - Health check validation
   - Traffic cutover

5. **Post-Deployment Verification** (senior-qa)
   - Smoke tests in production
   - Performance baseline comparison
   - Error rate monitoring
   - User acceptance validation

6. **Security Post-Check** (senior-secops)
   - Production security scan
   - Configuration validation
   - Compliance verification

## Deployment Strategies

### Rolling Update
- Gradual pod replacement
- Zero downtime
- Automatic rollback on failure

### Blue-Green
- Two identical environments
- Instant traffic switch
- Easy rollback

### Canary
- Gradual traffic shift (10% → 50% → 100%)
- Metric-based promotion
- Risk mitigation

## Rollback Procedure

If deployment fails:
1. Automatic rollback triggered
2. Previous version restored
3. Incident notification sent
4. Root cause analysis initiated

## Usage

When this command is invoked:

1. Specify target environment (staging/production)
2. Select deployment strategy
3. Confirm deployment approval (production only)
4. Orchestrator executes deployment workflow
5. Monitor until stable

## Required Information

Please provide:
- Target environment (staging | production)
- Deployment strategy (rolling | blue-green | canary)
- Version/tag to deploy
- Approval confirmation (for production)
- Rollback timeout (minutes)

---

**Orchestrator**: Begin by invoking `senior-qa` for pre-deployment validation, then coordinate `senior-secops` and `senior-devops` for deployment execution.
