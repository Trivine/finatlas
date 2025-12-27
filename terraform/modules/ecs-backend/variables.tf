variable "project_name" {
  description = "Name of the project"
  type        = string
}

variable "environment" {
  description = "Environment name"
  type        = string
}

variable "cpu" {
  description = "CPU units for the task (256, 512, 1024, 2048, 4096)"
  type        = number
  default     = 512
}

variable "memory" {
  description = "Memory for the task in MB"
  type        = number
  default     = 1024
}

variable "desired_count" {
  description = "Desired number of tasks"
  type        = number
  default     = 1
}

variable "ollama_model" {
  description = "Ollama model name"
  type        = string
  default     = "llama3.2"
}

variable "ollama_base_url" {
  description = "Ollama base URL"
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

variable "dynamodb_table_name" {
  description = "DynamoDB table name"
  type        = string
}

variable "dynamodb_table_arn" {
  description = "DynamoDB table ARN"
  type        = string
}

variable "vpc_id" {
  description = "VPC ID"
  type        = string
}

variable "subnet_ids" {
  description = "Subnet IDs for ECS tasks"
  type        = list(string)
}

variable "assign_public_ip" {
  description = "Assign public IP to tasks"
  type        = bool
  default     = false
}

variable "target_group_arn" {
  description = "ALB target group ARN"
  type        = string
}

variable "alb_security_group_id" {
  description = "ALB security group ID"
  type        = string
}

variable "efs_file_system_id" {
  description = "EFS file system ID for ChromaDB persistent storage"
  type        = string
  default     = ""
}

variable "efs_access_point_id" {
  description = "EFS access point ID for ChromaDB"
  type        = string
  default     = ""
}

variable "chroma_s3_bucket" {
  description = "S3 bucket for ChromaDB storage (alternative to EFS)"
  type        = string
  default     = ""
}

variable "chroma_s3_prefix" {
  description = "S3 prefix/folder for ChromaDB data"
  type        = string
  default     = "chroma_db"
}

variable "tags" {
  description = "Tags to apply to all resources"
  type        = map(string)
  default     = {}
}

