# Production Environment Variables
# Variables are defined here or can be passed via terraform.tfvars

variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "finatlas"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "prod"
}

variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "cpu" {
  description = "CPU units for ECS task (256, 512, 1024, 2048, 4096)"
  type        = number
  default     = 1024
}

variable "memory" {
  description = "Memory for ECS task in MB"
  type        = number
  default     = 2048
}

variable "desired_count" {
  description = "Desired number of ECS tasks"
  type        = number
  default     = 2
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
  description = "Secret key for application (use AWS Secrets Manager in production)"
  type        = string
  sensitive   = true
  default     = ""
}

variable "vpc_id" {
  description = "VPC ID (required for production)"
  type        = string
}

variable "vpc_subnet_ids" {
  description = "VPC subnet IDs (required for production)"
  type        = list(string)
}

variable "assign_public_ip" {
  description = "Assign public IP to ECS tasks (set to false if using NAT gateway)"
  type        = bool
  default     = false
}

variable "certificate_arn" {
  description = "ACM certificate ARN for HTTPS (recommended for production)"
  type        = string
  default     = ""
}

variable "tags" {
  description = "Tags to apply to all resources"
  type        = map(string)
  default = {
    Project     = "FinAtlas"
    ManagedBy   = "Terraform"
    Environment = "prod"
  }
}
