# AWS Deployment Steps

## 1. Prerequisites

Before starting deployment, confirm:

- AWS account is available.
- AWS region is selected.
- Domain name is available in Route 53 or can be pointed to AWS.
- Docker image can be built locally.
- Required environment variables are known.
- SMS, ambulance, and eSanjeevani integration credentials are available if needed.
- Production database sizing and backup requirements are approved.

Recommended AWS region:

- Use the region closest to users and approved by the operating organization.
- Keep all services in the same region unless disaster recovery requires otherwise.

## 2. Create AWS Network

1. Create a VPC for the environment.
2. Create at least two public subnets in different Availability Zones.
3. Create at least two private application subnets.
4. Create at least two private data subnets.
5. Attach an Internet Gateway to the VPC.
6. Add NAT Gateway for private subnet outbound access if required.
7. Configure route tables:
   - Public subnets route internet traffic to Internet Gateway.
   - Private subnets route outbound traffic through NAT Gateway.
8. Create security groups:
   - ALB security group.
   - ECS API security group.
   - ECS worker security group.
   - RDS security group.
   - Redis security group.

## 3. Create Storage

1. Create S3 bucket for the environment.
2. Enable block public access.
3. Enable server-side encryption.
4. Enable versioning for staging and production.
5. Create prefixes:

```text
attachments/
pdfs/
imports/
exports/
```

6. Add lifecycle rule for temporary import files if required.

## 4. Create Database

1. Create Amazon RDS PostgreSQL.
2. Select private data subnets.
3. Attach RDS security group.
4. Enable encryption at rest.
5. Enable automated backups.
6. Enable Multi-AZ for production.
7. Enable deletion protection for production.
8. Store database credentials in Secrets Manager.
9. Record the RDS endpoint for application configuration.

## 5. Create Redis/Valkey

1. Create ElastiCache Redis or Valkey.
2. Select private subnets.
3. Attach Redis security group.
4. Enable automatic failover for production where supported.
5. Enable encryption and auth token where required.
6. Store Redis connection details in Secrets Manager or SSM Parameter Store.

## 6. Create Container Registry

1. Create ECR repository:

```text
health-referral-python
```

2. Enable image scan on push.
3. Configure lifecycle policy to remove old untagged images.

## 7. Prepare Application Image

1. Ensure `Dockerfile` exists.
2. Build the image:

```bash
docker build -t health-referral-python .
```

3. Tag the image with Git SHA or release version:

```bash
docker tag health-referral-python:latest <account-id>.dkr.ecr.<region>.amazonaws.com/health-referral-python:<git-sha>
```

4. Log in to ECR:

```bash
aws ecr get-login-password --region <region> \
  | docker login --username AWS --password-stdin <account-id>.dkr.ecr.<region>.amazonaws.com
```

5. Push the image:

```bash
docker push <account-id>.dkr.ecr.<region>.amazonaws.com/health-referral-python:<git-sha>
```

## 8. Create IAM Roles

Create ECS task execution role with permissions for:

- Pulling images from ECR.
- Writing logs to CloudWatch.
- Reading required secrets.

Create ECS task role with least-privilege permissions for:

- S3 object read/write for the deployment bucket.
- Reading application secrets.
- Any required integration access.

Do not store AWS access keys inside the application container.

## 9. Create Load Balancer

1. Create Application Load Balancer in public subnets.
2. Attach ALB security group.
3. Create HTTPS listener on port `443`.
4. Attach ACM certificate.
5. Create HTTP listener on port `80`.
6. Redirect HTTP to HTTPS.
7. Create target group for API:
   - Target type: IP.
   - Protocol: HTTP.
   - Port: `8000`.
   - Health check path: `/health`.

## 10. Create ECS Cluster

1. Create ECS cluster.
2. Use Fargate capacity provider.
3. Enable container insights for production if approved.

## 11. Create API Task Definition

1. Create task definition for API.
2. Use the ECR image tag.
3. Set container port to `8000`.
4. Configure environment variables.
5. Configure secrets from Secrets Manager or SSM.
6. Configure CloudWatch log group.
7. Use command:

```bash
gunicorn app.main:app --worker-class uvicorn.workers.UvicornWorker --workers 2 --bind 0.0.0.0:8000
```

8. Set CPU and memory.
9. Attach task execution role and task role.

## 12. Create Worker Task Definition

1. Create task definition for Celery worker.
2. Use the same ECR image tag.
3. Configure environment variables and secrets.
4. Configure CloudWatch log group.
5. Use command:

```bash
celery -A app.tasks.celery_app.celery_app worker --loglevel=INFO
```

6. Attach task execution role and task role.

## 13. Create Scheduler Task Definition

Use this only if scheduled jobs are required.

1. Create task definition for Celery beat or scheduled ECS job.
2. Use the same image.
3. Ensure only one scheduler runs in production.
4. Configure logs and secrets.

Example command:

```bash
celery -A app.tasks.celery_app.celery_app beat --loglevel=INFO
```

## 14. Run Database Migration

Before starting the new API version:

1. Create a one-off ECS task using the application image.
2. Use the production or staging environment variables.
3. Run:

```bash
alembic upgrade head
```

4. Confirm migration completed successfully.
5. Check application logs for migration errors.

Important:

- Do not run migrations automatically in every API container at startup.
- Take a production RDS snapshot before major schema changes.

## 15. Create ECS Services

### API Service

1. Create ECS service from API task definition.
2. Set launch type/capacity provider to Fargate.
3. Place tasks in private application subnets.
4. Attach API security group.
5. Attach service to ALB target group.
6. Set desired count:
   - Dev: `1`
   - Staging: `1`
   - Production: `2` or more
7. Enable deployment rollback on failure.

### Worker Service

1. Create ECS service from worker task definition.
2. Place tasks in private application subnets.
3. Attach worker security group.
4. Set desired count:
   - Dev: `1`
   - Staging: `1`
   - Production: `1` or more based on queue volume

## 16. Configure DNS

1. Create or update Route 53 hosted zone.
2. Create DNS record:

```text
api.<domain>
```

3. Point the record to the Application Load Balancer.
4. Validate HTTPS certificate.

## 17. Configure Frontend

If deploying the React frontend on AWS:

1. Build frontend assets.
2. Upload assets to S3 static hosting bucket or serve through Nginx container.
3. Put CloudFront in front of frontend bucket.
4. Set frontend API base URL to:

```text
https://api.<domain>/api/v1
```

5. Add frontend domain to backend `ALLOWED_ORIGINS`.

## 18. Smoke Test

Run these checks after deployment:

1. Health:

```bash
curl https://api.<domain>/health
```

Expected:

```json
{"status":"ok"}
```

2. FHIR metadata:

```bash
curl https://api.<domain>/fhir/R4/metadata
```

3. Auth protected route:

```bash
curl https://api.<domain>/api/v1/auth/me
```

Expected:

```json
{"error":{"code":"UNAUTHORIZED"}}
```

4. OTP flow with a test registered user.
5. Patient registration.
6. Facility search.
7. Referral create.
8. Referral list.
9. Referral status update.
10. Worker logs show no repeated failures.

## 19. Configure Monitoring

1. Create CloudWatch log groups:

```text
/dhrs/<env>/api
/dhrs/<env>/worker
/dhrs/<env>/scheduler
/dhrs/<env>/migration
```

2. Create alarms:
   - ALB 5xx count.
   - ALB target unhealthy count.
   - ECS CPU high.
   - ECS memory high.
   - ECS task stopped unexpectedly.
   - RDS CPU high.
   - RDS free storage low.
   - RDS connections high.
   - Redis memory high.
   - Redis evictions.
   - Worker queue depth high.

3. Create notification topic using SNS.
4. Subscribe operations team emails or incident system.

## 20. Backup Verification

1. Confirm RDS automated backups are enabled.
2. Confirm point-in-time recovery window.
3. Take manual snapshot before production go-live.
4. Confirm S3 versioning is enabled.
5. Document restore procedure.
6. Perform one restore drill in staging.

## 21. Production Release Checklist

Before production deployment:

- Code is merged and tagged.
- Docker image is pushed to ECR with immutable tag.
- Staging deployment is successful.
- Staging smoke tests passed.
- Database migration reviewed.
- RDS snapshot completed.
- Secrets are configured.
- ECS task definitions are updated.
- CloudWatch alarms are active.
- Rollback image tag is known.

## 22. Rollback Steps

If deployment fails:

1. Open ECS service.
2. Select previous stable task definition.
3. Update service to previous task definition.
4. Wait for old tasks to become healthy.
5. Check:

```bash
curl https://api.<domain>/health
```

6. Check CloudWatch logs.
7. Validate key workflows.
8. Do not roll back database migrations unless a tested downgrade exists.

## 23. Ongoing Maintenance

Daily:

- Check alarms.
- Review failed worker jobs.
- Check API error rate.

Weekly:

- Review ECS resource usage.
- Review RDS storage and connections.
- Review Redis memory usage.
- Review CloudWatch logs for repeated errors.

Monthly:

- Review AWS costs.
- Patch dependencies.
- Rotate secrets if required.
- Test backup restore process.
- Review IAM permissions.

Before major releases:

- Run full test suite.
- Run migration in staging.
- Take RDS snapshot.
- Validate rollback path.

