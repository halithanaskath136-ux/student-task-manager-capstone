# Student Task Manager — Production-Shaped AWS Capstone

A small serverless task-management application packaged as an operations-ready AWS deployment template.

## What this project includes

- **Infrastructure as Code:** Terraform provisions the application infrastructure.
- **Application:** a static web UI served privately from S3 through CloudFront, with an HTTP API backed by Lambda and DynamoDB.
- **Backups:** DynamoDB point-in-time recovery (PITR) and an AWS Backup plan with daily recovery points.
- **Monitoring and alerts:** CloudWatch alarms for API 5xx responses, Lambda errors/throttles, and DynamoDB throttling; alarms notify an SNS email subscription.
- **Operations:** an architecture diagram and a runbook for two likely failures.

> This repository is a deployment template. It does not deploy itself and does not contain AWS credentials. A real deployment creates billable AWS resources. Review the plan and expected costs before applying Terraform.

## Architecture

```mermaid
flowchart TD
    U[Student / Browser] --> CF[CloudFront CDN]
    CF -->|Private origin access| S3[(Private S3 static website bucket)]
    U -->|HTTPS API requests| API[API Gateway HTTP API]
    API --> L[Lambda task API]
    L --> D[(DynamoDB task table)]
    D -. PITR + scheduled backup .-> B[AWS Backup vault]
    API --> CW[CloudWatch metrics and logs]
    L --> CW
    D --> CW
    CW -->|Alarm notifications| SNS[SNS email alert]
```

See [`docs/architecture.svg`](docs/architecture.svg) for a visual diagram.

## Repository layout

```text
student-task-manager-capstone/
├── README.md
├── terraform/
│   ├── versions.tf
│   ├── variables.tf
│   ├── main.tf
│   ├── monitoring.tf
│   ├── backup.tf
│   ├── outputs.tf
│   └── terraform.tfvars.example
├── lambda/
│   └── app.py
├── frontend/
│   ├── index.html
│   └── app.js
└── docs/
    ├── architecture.svg
    └── runbook.md
```

## Prerequisites

- An AWS account with permission to create the listed services.
- AWS CLI configured with a deployment identity (prefer temporary credentials / IAM Identity Center).
- Terraform 1.5 or later.
- Python 3.12 for local syntax checks (the Lambda runtime is configured as Python 3.12).

Do not commit access keys, secret values, personal data, or real student records.

## Deploy

1. Open a terminal in the repository root.
2. Review the region and notification email in `terraform/terraform.tfvars.example`.
3. Copy it to `terraform/terraform.tfvars` and edit the values. This file is ignored by Git.
4. From the `terraform` folder, run:

   ```bash
   terraform init
   terraform fmt -recursive
   terraform validate
   terraform plan
   ```

5. Read the plan carefully. Only continue if the resources and costs are understood:

   ```bash
   terraform apply
   ```

6. Confirm the SNS email subscription using the message sent to the configured address.
7. Open the `frontend_url` Terraform output to use the app.

## Verify the deployment

- Create a task, refresh the page, and confirm it remains listed.
- Update a task and then delete it.
- Open the API endpoint in a browser or use `curl` to check the API responds.
- In AWS Console, check CloudWatch log groups and alarms.
- Confirm DynamoDB PITR is enabled and the AWS Backup plan has a successful recovery point.

## Backups and recovery

- DynamoDB PITR is enabled for continuous recovery within AWS's supported recovery window.
- AWS Backup creates a daily recovery point and retains it for 7 days.
- The backup vault uses the default AWS Backup encryption key.
- Follow [`docs/runbook.md`](docs/runbook.md) for restore and incident procedures. Test restores in a non-production environment; a backup is not proven until a restore has been tested.

## Monitoring and alerting

CloudWatch alarms cover:
- API Gateway 5xx errors.
- Lambda function errors.
- Lambda throttles.
- DynamoDB read/write throttles.

Alarms publish to an SNS topic. Confirm the email subscription after deployment. The alarm thresholds are starter defaults and should be tuned using real traffic and service-level objectives.

## Tear down

When finished testing, from the `terraform` directory:

```bash
terraform destroy
```

Review the destroy plan first. Backups and data may be deleted with the stack; export anything you need before destroying it. CloudFront distributions can take time to disable and delete.

## Known scope and production hardening

This is a compact educational capstone, not a claim of production certification. Before handling real users or sensitive data, add authentication/authorization, input validation and rate limiting, a formal retention policy, multi-environment deployment, CI/CD, security review, cost budgets, and tested recovery objectives. The demo UI intentionally has no login and should contain only dummy data.
