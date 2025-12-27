output "alb_arn" {
  description = "ALB ARN"
  value       = aws_lb.backend.arn
}

output "alb_dns_name" {
  description = "ALB DNS name"
  value       = aws_lb.backend.dns_name
}

output "target_group_arn" {
  description = "Target group ARN"
  value       = aws_lb_target_group.backend.arn
}

output "alb_security_group_id" {
  description = "ALB security group ID"
  value       = aws_security_group.alb.id
}

output "alb_listener_arn" {
  description = "ALB listener ARN (HTTP)"
  value       = aws_lb_listener.backend_http.arn
}

