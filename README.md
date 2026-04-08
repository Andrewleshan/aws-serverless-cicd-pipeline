# AWS Serverless CI/CD Pipeline 🚀

A production-grade, fully automated CI/CD pipeline that deploys a serverless AWS application using **GitHub Actions** and **Terraform**. Every push triggers automated security scanning, infrastructure planning, and deployment — with zero manual intervention.

## Architecture

```
Developer Push
      │
      ▼
┌─────────────────────────────────────────┐
│           GitHub Actions                │
│                                         │
│  PR Opened:                             │
│  ┌─────────┐  ┌──────────┐  ┌────────┐ │
│  │  tfsec  │→ │  tf plan │→ │ PR     │ │
│  │ Security│  │ Validate │  │Comment │ │
│  └─────────┘  └──────────┘  └────────┘ │
│                                         │
│  Merge to Main:                         │
│  ┌─────────┐  ┌──────────┐  ┌────────┐ │
│  │ Package │→ │ tf apply │→ │  SNS   │ │
│  │ Lambda  │  │  Deploy  │  │ Notify │ │
│  └─────────┘  └──────────┘  └────────┘ │
└─────────────────────────────────────────┘
      │
      ▼
┌─────────────────────────────────────────┐
│              AWS Infrastructure         │
│                                         │
│  API Gateway → Lambda → S3 Artifacts    │
│                  │                      │
│                  → CloudWatch + X-Ray   │
│                  → SNS Alerts           │
│                                         │
│  Remote State: S3 + DynamoDB Lock       │
└─────────────────────────────────────────┘
```

## Pipeline Flow

### On Pull Request
1. **Security Scan** — tfsec scans Terraform for vulnerabilities
2. **Format Check** — `terraform fmt` enforces code style
3. **Validation** — `terraform validate` checks syntax
4. **Plan** — `terraform plan` shows exactly what will change
5. **PR Comment** — Plan output posted automatically as a PR comment

### On Merge to Main
1. **Security Scan** — tfsec runs again (hard fail this time)
2. **Package Lambda** — Python code zipped with dependencies
3. **Terraform Apply** — Infrastructure deploys automatically
4. **SNS Notification** — Email alert on success or failure

## AWS Resources Deployed

| Resource | Purpose |
|---|---|
| Lambda Function | Application logic (Python 3.11) |
| API Gateway (HTTP) | REST endpoints |
| S3 Bucket (artifacts) | Processed data storage |
| S3 Bucket (state) | Terraform remote state |
| DynamoDB Table | Terraform state locking |
| CloudWatch Alarms | Error, duration, throttle monitoring |
| CloudWatch Dashboard | Real-time metrics visibility |
| SNS Topic | Deployment and alert notifications |
| IAM Role | Least-privilege Lambda execution |

## Security Features

- ✅ **tfsec** — automated Terraform security scanning on every PR
- ✅ **S3 encryption** — AES256 on all buckets
- ✅ **Remote state encryption** — Terraform state encrypted at rest
- ✅ **IAM least privilege** — Lambda role has minimum required permissions
- ✅ **S3 public access blocked** — no public buckets
- ✅ **X-Ray tracing** — full request tracing on Lambda
- ✅ **No hardcoded credentials** — all secrets via GitHub Secrets

## API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | /health | Health check — returns deployment info |
| POST | /process | Process and store data to S3 |

### Health Check Response
```json
{
  "status": "healthy",
  "project": "cicd-pipeline",
  "environment": "production",
  "timestamp": "2026-01-01T00:00:00",
  "deployedBy": "GitHub Actions CI/CD Pipeline"
}
```

## Setup & Deployment

### Prerequisites
- AWS Account with programmatic access
- GitHub repository
- Terraform 1.7+

### 1. Configure GitHub Secrets
Add these secrets to your GitHub repository (Settings → Secrets → Actions):

```
AWS_ACCESS_KEY_ID      — Your AWS access key
AWS_SECRET_ACCESS_KEY  — Your AWS secret key
SNS_TOPIC_ARN          — SNS topic ARN (after first deploy)
```

### 2. Bootstrap Terraform State
Run once manually to create the S3 state bucket and DynamoDB lock table:
```bash
cd terraform
terraform init -backend=false
terraform apply -target=aws_s3_bucket.terraform_state \
                -target=aws_s3_bucket_versioning.terraform_state \
                -target=aws_s3_bucket_server_side_encryption_configuration.terraform_state \
                -target=aws_s3_bucket_public_access_block.terraform_state \
                -target=aws_dynamodb_table.terraform_lock
```

### 3. Re-initialize with Remote State
```bash
terraform init
```

### 4. Push to GitHub — Pipeline Takes Over
```bash
git add .
git commit -m "feat: initial pipeline setup"
git push origin main
```

### 5. Watch it Deploy
Go to GitHub → Actions tab → Watch the pipeline run in real time.

## Monitoring

CloudWatch Dashboard auto-created:
- Lambda invocations, errors, duration
- API Gateway request count, 4XX, 5XX errors

CloudWatch Alarms configured:
- Lambda errors > 5 in 60 seconds
- Lambda duration > 20 seconds average
- Lambda throttles > 10 in 60 seconds
- API 5XX errors > 10 in 60 seconds

All alarms send SNS email notifications.

## Tech Stack

| Tool | Purpose |
|---|---|
| GitHub Actions | CI/CD orchestration |
| Terraform 1.7 | Infrastructure as Code |
| tfsec | Terraform security scanning |
| AWS Lambda | Serverless compute (Python 3.11) |
| AWS API Gateway | HTTP endpoints |
| AWS S3 | Artifact and state storage |
| AWS DynamoDB | Terraform state locking |
| AWS CloudWatch | Monitoring and alerting |
| AWS SNS | Notifications |
| AWS X-Ray | Distributed tracing |

## Author

**Andrew Leshan** — AWS Cloud & DevOps Engineer, Nairobi Kenya  
📧 leshanandrew76@gmail.com  
🔗 [github.com/Andrewleshan](https://github.com/Andrewleshan)  
🌐 [andrewleshan.github.io](https://andrewleshan.github.io)
