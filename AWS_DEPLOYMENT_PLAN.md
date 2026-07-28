# AWS Deployment Plan

## 1. Objective

Deploy and maintain the Health Referral Python backend on AWS using managed services wherever possible. The target setup should be secure, scalable, observable, and easy to operate by a small maintenance team.

This plan covers the Python backend in this repository and assumes the existing React frontend can be deployed separately as static assets.

## 2. Recommended Architecture

```text
Users
  -> Route 53
  -> AWS Certificate Manager TLS certificate
  -> Application Load Balancer
      -> ECS Fargate service: FastAPI API

ECS Fargate service: Celery workers
ECS Fargate scheduled task or service: Celery beat/scheduler

Amazon RDS PostgreSQL Multi-AZ
Amazon ElastiCache Redis/Valkey
Amazon S3
AWS Secrets Manager / SSM Parameter Store
Amazon CloudWatch Logs, Metrics, and Alarms
Amazon ECR
GitHub Actions or AWS CodePipeline
```

## 3. AWS Services

| Need | AWS Service | Purpose |
|---|---|---|
| Container registry | Amazon ECR | Store Docker images for API and worker deployments |
| API hosting | Amazon ECS on Fargate | Run FastAPI containers without managing servers |
| Background jobs | Amazon ECS on Fargate | Run Celery worker containers separately from API |
| Scheduled jobs | ECS scheduled tasks or Celery beat | Run escalation checks and recurring jobs |
| HTTP routing | Application Load Balancer | Public HTTPS entry point and health checks |
| DNS | Route 53 | Domain management |
| TLS | AWS Certificate Manager | Managed SSL/TLS certificate |
| Database | Amazon RDS PostgreSQL | Persistent relational data |
| Cache/queue | ElastiCache Redis or Valkey | OTP, JWT blocklist, Celery broker, cache |
| File storage | Amazon S3 | Referral PDFs, attachments, and import files |
| Secrets | Secrets Manager or SSM Parameter Store | Store credentials and sensitive config |
| Logs/alerts | CloudWatch | Logs, metrics, alarms, dashboards |
| Network isolation | VPC, private subnets, security groups | Protect internal services |

## 4. Environment Strategy

Use separate AWS environments:

- `dev`: low-cost environment for development validation.
- `staging`: production-like environment for UAT and release validation.
- `prod`: highly available environment for live usage.

Production should use:

- Multi-AZ RDS PostgreSQL.
- Redis/Valkey with automatic failover where budget allows.
- ECS tasks spread across at least two Availability Zones.
- S3 bucket versioning for important generated and uploaded files.
- CloudWatch alarms for API, worker, database, Redis, and load balancer health.

## 5. Network Design

Use one VPC per environment.

Recommended subnet layout:

- Public subnets:
  - Application Load Balancer.
  - NAT Gateway if private ECS tasks need outbound internet.
- Private application subnets:
  - ECS API tasks.
  - ECS worker tasks.
- Private data subnets:
  - RDS PostgreSQL.
  - ElastiCache Redis/Valkey.

Security group rules:

- ALB accepts inbound HTTPS from the internet.
- ECS API accepts inbound traffic only from ALB.
- ECS workers do not accept public inbound traffic.
- RDS accepts inbound PostgreSQL only from ECS security groups.
- Redis accepts inbound only from ECS security groups.
- S3 access is through IAM roles, not static keys, where possible.

## 6. Compute Design

### API Service

Run the FastAPI backend as an ECS Fargate service.

Recommended command:

```bash
gunicorn app.main:app \
  --worker-class uvicorn.workers.UvicornWorker \
  --workers 2 \
  --bind 0.0.0.0:8000
```

Start with:

- Desired tasks: `2`
- CPU: `0.5 vCPU`
- Memory: `1 GB`
- Health check path: `/health`

Scale based on:

- CPU utilization.
- Memory utilization.
- ALB request count per target.
- Response latency.

### Worker Service

Run Celery workers as a separate ECS Fargate service.

Recommended command:

```bash
celery -A app.tasks.celery_app.celery_app worker --loglevel=INFO
```

Start with:

- Desired tasks: `1`
- CPU: `0.5 vCPU`
- Memory: `1 GB`

Scale based on:

- Redis queue depth.
- Worker CPU/memory.
- Delayed job processing time.

### Scheduler

Use either:

- ECS scheduled task for simple periodic jobs.
- Celery beat if the app owns several recurring schedules.

For this system, Celery beat is acceptable for escalation and scheduled maintenance jobs, but ensure only one scheduler instance runs in production.

## 7. Database Design

Use Amazon RDS PostgreSQL.

Production recommendation:

- Multi-AZ deployment.
- Automated backups enabled.
- Point-in-time recovery enabled.
- Deletion protection enabled.
- Storage autoscaling enabled.
- Encryption at rest enabled.
- Private subnet only.

Migration strategy:

- Run Alembic migrations as a one-off ECS task before deploying the new API version.
- Never run schema migrations automatically inside normal API startup.

## 8. Redis/Queue Design

Use ElastiCache Redis or Valkey.

Redis is used for:

- OTP storage.
- OTP rate limits.
- JWT blocklist.
- Facility finder cache.
- Celery broker/backend.

Production recommendation:

- Private subnet only.
- Encryption in transit where supported.
- Authentication token where supported.
- Automatic failover for production.

## 9. S3 Storage Design

Use separate buckets or prefixes per environment.

Recommended prefixes:

```text
attachments/
pdfs/
imports/
exports/
```

Enable:

- Block public access.
- Server-side encryption.
- Bucket versioning for production.
- Lifecycle rules for temporary import files.
- IAM role-based access from ECS tasks.

## 10. Configuration and Secrets

Use environment variables for non-sensitive settings and Secrets Manager or SSM Parameter Store for sensitive values.

Important settings:

```text
APP_VERSION
APP_BASE_URL
DATABASE_URL
REDIS_URL
JWT_SECRET
SESSION_TIMEOUT_MINUTES
MOBILE_HASH_SALT
OTP_VALIDITY_SECONDS
OTP_RATE_LIMIT_PER_HOUR
ALLOWED_ORIGINS
S3_BUCKET
S3_REGION
PDF_OUTPUT_DIR
EMRI_WEBHOOK_SECRET
SMS_GATEWAY_URL
SMS_GATEWAY_API_KEY
ESANJEEVANI_BASE_URL
```

Prefer IAM task roles over static AWS access keys for S3.

## 11. CI/CD Strategy

Recommended pipeline:

1. Run lint and tests.
2. Build Docker image.
3. Push image to ECR.
4. Deploy to `dev`.
5. Run smoke tests.
6. Deploy to `staging`.
7. Run UAT and smoke tests.
8. Run Alembic migration task for production.
9. Deploy production ECS services.
10. Run production smoke tests.

Use immutable image tags:

```text
health-referral-python:<git-sha>
health-referral-python:<release-version>
```

Avoid deploying `latest` to production.

## 12. Observability

CloudWatch log groups:

- `/dhrs/prod/api`
- `/dhrs/prod/worker`
- `/dhrs/prod/scheduler`
- `/dhrs/prod/migrations`

Recommended alarms:

- ALB 5xx errors.
- ALB target unhealthy count.
- API task CPU and memory high.
- API task restart count.
- Worker task restart count.
- RDS CPU high.
- RDS free storage low.
- RDS connections high.
- Redis CPU/memory high.
- Redis evictions.
- Celery queue depth high.

Recommended dashboards:

- API request rate, error rate, latency.
- Worker queue depth and job failure count.
- RDS health.
- Redis health.
- ECS task health.

## 13. Backup and Recovery

RDS:

- Daily automated backups.
- Point-in-time recovery.
- Manual snapshot before major releases.
- Regular restore drill in staging.

S3:

- Versioning enabled in production.
- Lifecycle policy for old temporary files.
- Optional cross-region replication for high criticality.

Secrets:

- Store in Secrets Manager or SSM.
- Rotate sensitive secrets periodically.

## 14. Security

Minimum security requirements:

- HTTPS only.
- Private RDS and Redis.
- No public IPs for ECS tasks.
- Least-privilege IAM roles.
- S3 block public access.
- Secrets outside source code.
- CloudWatch logs with sensitive headers redacted.
- Database encryption at rest.
- Regular dependency scanning.

Optional hardening:

- AWS WAF in front of ALB or CloudFront.
- VPC endpoints for S3, ECR, CloudWatch, and Secrets Manager.
- GuardDuty and Security Hub.
- AWS Backup policies.

## 15. Release Strategy

Use rolling ECS deployments for normal releases.

For high-risk releases:

- Deploy to staging first.
- Run database migration compatibility checks.
- Use blue/green deployment if downtime risk is unacceptable.
- Keep previous Docker image available for rollback.

Rollback strategy:

1. Stop traffic to new task definition.
2. Revert ECS service to previous task definition.
3. Verify `/health`.
4. Verify key workflows.
5. Only roll back database migrations if explicitly designed and tested.

## 16. Production Readiness Checklist

- Docker image builds successfully.
- `/health` returns `200`.
- Alembic migrations run cleanly.
- API can connect to RDS.
- API can connect to Redis.
- Worker can connect to Redis and database.
- S3 upload/download path is verified.
- Secrets are loaded from AWS-managed secret storage.
- CloudWatch logs are visible.
- Alarms are configured.
- Backups are enabled.
- Smoke tests pass in staging.
- Rollback path is documented and tested.

