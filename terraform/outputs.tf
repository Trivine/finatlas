output "api_url" {
  description = "API Gateway endpoint URL"
  value       = module.api_gateway.api_url
}

output "frontend_url" {
  description = "Frontend CloudFront URL"
  value       = module.frontend.cloudfront_url
}

output "lambda_function_name" {
  description = "Lambda function name"
  value       = module.lambda_backend.function_name
}

