# Operations Runbook

## Service summary

**Application:** Student Task Manager  
**Region default:** `ap-south-1` (Mumbai)  
**Frontend:** CloudFront → private S3 origin  
**API:** API Gateway HTTP API → Lambda → DynamoDB  
**Monitoring:** CloudWatch alarms and logs → SNS email topic  
**Data recovery:** DynamoDB point-in-time recovery and AWS Backup daily recovery points

Use the AWS Console or AWS CLI with an authorized operator role. Do not paste credentials into tickets or this repository.

## First response checklist

1. Record the time, user-visible symptom, affected URL/API route, and any recent deployment.
2. Check the CloudWatch alarm state and recent metric graph.
3. Check API Gateway access logs and the Lambda log group `/aws/lambda/student-task-manager-api`.
4. Check DynamoDB table status and throttling metrics.
5. Avoid deleting or replacing data resources during investigation.
6. Communicate status and record every operational change.

## Failure 1 — API returns HTTP 5xx / Lambda errors

**Symptoms**
- Browser cannot load tasks or shows an API error.
- CloudWatch alarm `student-task-manager-api-5xx` or `student-task-manager-lambda-errors` enters ALARM.

**Triage**
1. Open CloudWatch → Alarms and identify which alarm fired.
2. Open CloudWatch → Log groups → `/aws/lambda/student-task-manager-api`.
3. Inspect the newest failed invocation and note the exception type and request ID. Do not record personal data.
4. Check Lambda → Configuration → Environment variables; confirm `TABLE_NAME` matches the provisioned DynamoDB table.
5. Check Lambda execution role permissions and DynamoDB table status.
6. Check API Gateway stage access logs for integration errors.

**Mitigation**
- If a recent code/configuration release caused the failure, roll back to the last known-good Lambda artifact/configuration using the team's approved release process.
- If the table name or IAM policy is wrong, correct the Terraform source, run `terraform plan`, review it, and apply the reviewed change.
- Do not manually broaden IAM permissions to `*` as a quick fix.

**Recovery verification**
- Invoke the API and confirm it returns a successful response.
- Reload the frontend and confirm tasks list.
- Confirm the alarm returns to OK and logs show no new errors.

## Failure 2 — Tasks are missing or data was changed/deleted accidentally

**Symptoms**
- A task is unexpectedly absent or task data is incorrect.
- An operator suspects accidental deletion or unwanted modification.

**Triage**
1. Stop any further bulk edits or cleanup actions.
2. Record the approximate time the data was last known to be correct.
3. Confirm the DynamoDB table name and inspect CloudTrail / application logs if enabled and available.
4. Check DynamoDB → Backups → Point-in-time recovery to confirm PITR is enabled.
5. Check AWS Backup → Backup vaults → `student-task-manager-backup-vault` for the latest completed recovery point.

**Recovery**
1. Prefer restoring to a **new table name** in a controlled recovery environment; do not overwrite the current table immediately.
2. For PITR, choose a restore timestamp just before the unwanted change and restore to a new table.
3. Alternatively, use the latest successful AWS Backup recovery point to restore to a new table.
4. Validate item counts and sample records with an authorized reviewer.
5. Plan a controlled application cutover by updating the Terraform table reference / Lambda environment to the recovered table. Review the plan before applying.
6. Keep the original table until the owner approves the recovery and retention requirements are met.

**Recovery verification**
- Confirm expected tasks are present in the restored table.
- Run create, list, update, and delete smoke tests using dummy data.
- Confirm monitoring is active for the recovered resources.
- Document the recovery timestamp, recovery point, approver, and outcome.

## Backup checks

- Verify DynamoDB PITR remains enabled.
- Verify the AWS Backup plan has a completed daily recovery point.
- Perform a test restore periodically in a separate environment.
- A configured backup plan alone does not prove recoverability; test restores and document the result.

## Escalation

Escalate to the cloud account owner / internship mentor if:
- An alarm persists after the documented checks.
- A restore is required.
- IAM or account permissions prevent safe diagnosis.
- The issue may affect real user data.

Do not perform destructive recovery or production changes without authorization.
