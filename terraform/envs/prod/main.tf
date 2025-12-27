# Production Environment Configuration
terraform {
  required_version = ">= 1.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # Use S3 backend for production (configure in terraform.tfvars)
  backend "s3" {
    # These will be provided via backend config or -backend-config flag
    # bucket = "your-terraform-state-bucket"
    # key    = "finatlas/prod/terraform.tfstate"
    # region = "us-east-1"
    # encrypt = true
    # dynamodb_table = "terraform-state-lock"
  }
}

# AWS Provider Configuration
provider "aws" {
  region = var.aws_region

  default_tags {
    tags = merge(var.tags, {
      Environment = var.environment
      Project     = var.project_name
      ManagedBy   = "Terraform"
    })
  }
}

# Data sources
data "aws_caller_identity" "current" {}
data "aws_region" "current" {}

# Module for DynamoDB (knowledge base storage)
module "dynamodb" {
  source = "../../modules/dynamodb"

  project_name = var.project_name
  environment  = var.environment

  tags = var.tags
}

# Module for ALB
module "alb" {
  source = "../../modules/alb"

  project_name    = var.project_name
  environment     = var.environment
  vpc_id          = var.vpc_id
  subnet_ids      = var.vpc_subnet_ids
  certificate_arn = var.certificate_arn

  tags = var.tags
}

# Module for ECS Backend
module "ecs_backend" {
  source = "../../modules/ecs-backend"

  project_name       = var.project_name
  environment        = var.environment
  cpu                = var.cpu
  memory             = var.memory
  desired_count      = var.desired_count
  ollama_model       = var.ollama_model
  ollama_base_url    = var.ollama_base_url
  chroma_db_path     = var.chroma_db_path
  secret_key         = var.secret_key
  dynamodb_table_name = module.dynamodb.table_name
  dynamodb_table_arn  = module.dynamodb.table_arn
  vpc_id             = var.vpc_id
  subnet_ids         = var.vpc_subnet_ids
  assign_public_ip   = var.assign_public_ip
  target_group_arn   = module.alb.target_group_arn
  alb_security_group_id = module.alb.alb_security_group_id

  tags = var.tags
}

# Module for API Gateway
module "api_gateway" {
  source = "../../modules/api-gateway"

  project_name      = var.project_name
  environment       = var.environment
  alb_listener_arn  = module.alb.alb_listener_arn
  vpc_id            = var.vpc_id
  vpc_link_subnet_ids = var.vpc_subnet_ids

  tags = var.tags
}

# Module for Frontend (S3 + CloudFront)
module "frontend" {
  source = "../../modules/frontend"

  project_name    = var.project_name
  environment     = var.environment
  api_gateway_url = module.api_gateway.api_url

  tags = var.tags
}

# Outputs
output "api_gateway_url" {
  description = "API Gateway URL"
  value       = module.api_gateway.api_url
}

output "alb_dns_name" {
  description = "ALB DNS name"
  value       = module.alb.alb_dns_name
}

output "frontend_url" {
  description = "CloudFront distribution URL for frontend"
  value       = module.frontend.cloudfront_url
}

output "ecs_service_name" {
  description = "ECS service name"
  value       = module.ecs_backend.ecs_service_name
}

output "ecr_repository_url" {
  description = "ECR repository URL"
  value       = module.ecs_backend.ecr_repository_url
}

output "dynamodb_table_name" {
  description = "DynamoDB table name"
  value       = module.dynamodb.table_name
}

output "s3_bucket_name" {
  description = "S3 bucket name for frontend"
  value       = module.frontend.s3_bucket_name
}

output "cloudfront_distribution_id" {
  description = "CloudFront distribution ID"
  value       = module.frontend.cloudfront_distribution_id
}
