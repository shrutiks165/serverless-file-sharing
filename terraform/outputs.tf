output "api_base_url" {
  value = aws_apigatewayv2_api.api.api_endpoint
}

output "s3_bucket_name" {
  value = aws_s3_bucket.files.id
}

output "dynamodb_table_name" {
  value = aws_dynamodb_table.files.name
}

output "secret_name" {
  value = aws_secretsmanager_secret.app_secret.name
}

output "demo_username" {
  value = var.demo_username
}
