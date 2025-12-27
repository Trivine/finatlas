# This file is kept for backward compatibility
# For new deployments, use terraform/envs/{dev|prod}/main.tf instead

terraform {
  required_version = ">= 1.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  backend "local" {
    path = "terraform.tfstate"
  }
}

# Include AWS settings
module "aws_settings" {
  source = "./modules/aws-settings"
  
  aws_region = var.aws_region
  environment = var.environment
  project_name = var.project_name
}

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

# Module for Lambda backend
module "lambda_backend" {
  source = "./modules/lambda-backend"

  project_name     = var.project_name
  environment      = var.environment
  lambda_timeout   = var.lambda_timeout
  lambda_memory    = var.lambda_memory
  ollama_model     = var.ollama_model
  ollama_base_url  = var.ollama_base_url
  chroma_db_path   = var.chroma_db_path
  secret_key       = var.secret_key

  dynamodb_table_name = module.dynamodb.table_name
  dynamodb_table_arn  = module.dynamodb.table_arn

  tags = var.tags
}

# Module for API Gateway
module "api_gateway" {
  source = "./modules/api-gateway"

  project_name    = var.project_name
  environment     = var.environment
  lambda_function_arn = module.lambda_backend.function_arn
  lambda_function_invoke_arn = module.lambda_backend.function_invoke_arn

  tags = var.tags
}

# Module for DynamoDB (knowledge base storage)
module "dynamodb" {
  source = "./modules/dynamodb"

  project_name = var.project_name
  environment  = var.environment

  tags = var.tags
}

# Module for Frontend (S3 + CloudFront)
module "frontend" {
  source = "./modules/frontend"

  project_name       = var.project_name
  environment        = var.environment
  api_gateway_url    = module.api_gateway.api_url

  tags = var.tags
}

# Outputs
output "api_gateway_url" {
  description = "API Gateway URL"
  value       = module.api_gateway.api_url
}

output "frontend_url" {
  description = "CloudFront distribution URL for frontend"
  value       = module.frontend.cloudfront_url
}

output "lambda_function_name" {
  description = "Lambda function name"
  value       = module.lambda_backend.function_name
}

output "dynamodb_table_name" {
  description = "DynamoDB table name"
  value       = module.dynamodb.table_name
}

output "s3_bucket_name" {
  description = "S3 bucket name for frontend"
  value       = module.frontend.s3_bucket_name
}

