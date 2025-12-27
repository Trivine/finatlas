# Development Environment Variables
# Variables are defined here or can be passed via terraform.tfvars

variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "finatlas"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "dev"
}

variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "cpu" {
  description = "CPU units for ECS task (256, 512, 1024, 2048, 4096)"
  type        = number
  default     = 512
}

variable "memory" {
  description = "Memory for ECS task in MB"
  type        = number
  default     = 1024
}

variable "desired_count" {
  description = "Desired number of ECS tasks"
  type        = number
  default     = 1
}

variable "ollama_model" {
  description = "Ollama model name"
  type        = string
  default     = "llama3.2"
}

variable "ollama_base_url" {
  description = "Ollama base URL (must be accessible from ECS tasks)"
  type        = string
  default     = ""
}

variable "chroma_db_path" {
  description = "ChromaDB path"
  type        = string
  default     = "/tmp/chroma_db"
}

variable "secret_key" {
  description = "Secret key for application"
  type        = string
  sensitive   = true
  default     = ""
}

variable "vpc_id" {
  description = "VPC ID (optional, uses default VPC if not specified)"
  type        = string
  default     = ""
}

variable "vpc_subnet_ids" {
  description = "VPC subnet IDs (optional, uses default subnets if not specified)"
  type        = list(string)
  default     = []
}

variable "assign_public_ip" {
  description = "Assign public IP to ECS tasks (required if subnets don't have NAT gateway)"
  type        = bool
  default     = true
}

variable "certificate_arn" {
  description = "ACM certificate ARN for HTTPS (optional)"
  type        = string
  default     = ""
}

variable "tags" {
  description = "Tags to apply to all resources"
  type        = map(string)
  default = {
    Project     = "FinAtlas"
    ManagedBy   = "Terraform"
    Environment = "dev"
  }
}
