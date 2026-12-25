output "frontend_url" {
  description = "CloudFront URL for the web application."
  value       = "https://${aws_cloudfront_distribution.site.domain_name}"
}

output "api_endpoint" {
  description = "HTTP API endpoint."
  value       = aws_apigatewayv2_api.http.api_endpoint
}

output "dynamodb_table_name" {
  description = "DynamoDB table storing tasks."
  value       = aws_dynamodb_table.tasks.name
}

output "sns_alert_topic_arn" {
  description = "SNS topic receiving CloudWatch alarm notifications."
  value       = aws_sns_topic.alerts.arn
}
