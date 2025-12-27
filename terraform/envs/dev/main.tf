# Development Environment Configuration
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

# S3 bucket for ChromaDB storage (cost-effective alternative to EFS)
resource "aws_s3_bucket" "chroma_db" {
  bucket = "${var.project_name}-${var.environment}-chromadb-storage"

  tags = merge(var.tags, {
    Name = "${var.project_name}-${var.environment}-chromadb-storage"
  })
}

resource "aws_s3_bucket_versioning" "chroma_db" {
  bucket = aws_s3_bucket.chroma_db.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "chroma_db" {
  bucket = aws_s3_bucket.chroma_db.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "chroma_db" {
  bucket = aws_s3_bucket.chroma_db.id

  rule {
    id     = "transition-to-ia"
    status = "Enabled"
    filter {}
    
    transition {
      days          = 30
      storage_class = "STANDARD_IA"
    }
  }

  rule {
    id     = "delete-old-versions"
    status = "Enabled"
    filter {}

    noncurrent_version_expiration {
      noncurrent_days = 90
    }
  }
}

resource "aws_s3_bucket_public_access_block" "chroma_db" {
  bucket = aws_s3_bucket.chroma_db.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Get VPC ID from first subnet if VPC ID not provided
data "aws_subnet" "subnet" {
  count = var.vpc_id == "" && length(var.vpc_subnet_ids) > 0 ? 1 : 0
  id    = var.vpc_subnet_ids[0]
}

# Default VPC data source (only if VPC ID and subnet IDs both not provided)
data "aws_vpc" "default" {
  count   = var.vpc_id == "" && length(var.vpc_subnet_ids) == 0 ? 1 : 0
  default = true
}

# Get all subnets in the default VPC (only if subnet IDs not provided)
data "aws_subnets" "default" {
  count = var.vpc_subnet_ids == [] && var.vpc_id == "" ? 1 : 0
  filter {
    name   = "vpc-id"
    values = [data.aws_vpc.default[0].id]
  }
}

# Local values for subnet handling
locals {
  # VPC ID to use - from var, subnet, or default VPC
  vpc_id_to_use = var.vpc_id != "" ? var.vpc_id : (
    length(var.vpc_subnet_ids) > 0 && length(data.aws_subnet.subnet) > 0 ? data.aws_subnet.subnet[0].vpc_id : (
      length(data.aws_vpc.default) > 0 ? data.aws_vpc.default[0].id : ""
    )
  )
  
  # Get subnet IDs - use provided ones or default VPC subnets
  subnet_ids_to_use = var.vpc_subnet_ids != [] ? var.vpc_subnet_ids : (
    length(data.aws_subnets.default) > 0 && length(data.aws_subnets.default[0].ids) >= 2 ? data.aws_subnets.default[0].ids : []
  )
}

# Module for ALB (created before API Gateway)
module "alb" {
  source = "../../modules/alb"

  project_name              = var.project_name
  environment               = var.environment
  vpc_id                    = local.vpc_id_to_use
  subnet_ids                = local.subnet_ids_to_use
  certificate_arn           = var.certificate_arn
  vpc_link_security_group_id = ""  # Will be updated after API Gateway is created

  tags = var.tags
}

# Note: Using S3 for ChromaDB storage instead of EFS for cost savings
# EFS module removed - S3 is much cheaper for storage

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
  chroma_db_path     = "/tmp/chroma_db"  # Use local temp (S3 handles persistence)
  secret_key         = var.secret_key
  dynamodb_table_name = module.dynamodb.table_name
  dynamodb_table_arn  = module.dynamodb.table_arn
  vpc_id             = local.vpc_id_to_use
  subnet_ids         = local.subnet_ids_to_use
  assign_public_ip   = var.assign_public_ip
  target_group_arn   = module.alb.target_group_arn
  alb_security_group_id = module.alb.alb_security_group_id
  chroma_s3_bucket   = aws_s3_bucket.chroma_db.id
  chroma_s3_prefix   = "chroma_db"

  tags = var.tags
}

# Module for API Gateway
module "api_gateway" {
  source = "../../modules/api-gateway"

  project_name        = var.project_name
  environment         = var.environment
  alb_listener_arn    = module.alb.alb_listener_arn
  vpc_id              = local.vpc_id_to_use
  vpc_link_subnet_ids = local.subnet_ids_to_use

  tags = var.tags
}

# Security group rule to allow API Gateway VPC Link to access ALB
resource "aws_security_group_rule" "alb_from_vpc_link" {
  type                     = "ingress"
  from_port                = 80
  to_port                  = 80
  protocol                 = "tcp"
  source_security_group_id = module.api_gateway.vpc_link_security_group_id
  security_group_id        = module.alb.alb_security_group_id
  description              = "HTTP from API Gateway VPC Link"
}

# Module for Frontend (S3 + CloudFront)
# Using ALB directly since API Gateway has VPC Link connectivity issues
module "frontend" {
  source = "../../modules/frontend"

  project_name    = var.project_name
  environment     = var.environment
  api_gateway_url = "http://${module.alb.alb_dns_name}"

  tags = var.tags
}

# Outputs
output "api_gateway_url" {
  description = "API Gateway URL"
  value       = module.api_gateway.api_url
}

output "alb_url" {
  description = "ALB URL (direct backend access)"
  value       = "http://${module.alb.alb_dns_name}"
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

output "subnet_ids_used" {
  description = "Subnet IDs being used"
  value       = local.subnet_ids_to_use
}

output "vpc_id_used" {
  description = "VPC ID being used"
  value       = local.vpc_id_to_use
}
