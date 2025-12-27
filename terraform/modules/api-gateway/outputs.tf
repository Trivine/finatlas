output "api_url" {
  description = "API Gateway URL"
  value       = "${aws_apigatewayv2_api.api.api_endpoint}/${aws_apigatewayv2_stage.default.name}"
}

output "api_id" {
  description = "API Gateway ID"
  value       = aws_apigatewayv2_api.api.id
}

output "vpc_link_security_group_id" {
  description = "Security group ID of the API Gateway VPC Link"
  value       = aws_security_group.vpc_link.id
}
