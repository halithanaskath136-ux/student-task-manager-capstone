variable "aws_region" {
  description = "AWS region for the application."
  type        = string
  default     = "ap-south-1"
}

variable "project_name" {
  description = "Short lowercase project name used in resource names."
  type        = string
  default     = "student-task-manager"
}

variable "alert_email" {
  description = "Email address that receives CloudWatch alarm notifications. Confirm the SNS subscription after deployment."
  type        = string
  default     = ""
}

variable "backup_retention_days" {
  description = "Number of days to retain daily AWS Backup recovery points."
  type        = number
  default     = 7
}
