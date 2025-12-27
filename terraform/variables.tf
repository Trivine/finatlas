variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "finatlas"
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "lambda_timeout" {
  description = "Lambda function timeout in seconds"
  type        = number
  default     = 900  # 15 minutes max for Lambda
}

variable "lambda_memory" {
  description = "Lambda function memory in MB"
  type        = number
  default     = 512
}

variable "ollama_model" {
  description = "Ollama model name"
  type        = string
  default     = "llama3.2"
}

variable "ollama_base_url" {
  description = "Ollama base URL (must be accessible from Lambda)"
  type        = string
  default     = ""
}

variable "chroma_db_path" {
  description = "ChromaDB path (will use S3 or DynamoDB in Lambda)"
  type        = string
  default     = "/tmp/chroma_db"
}

variable "secret_key" {
  description = "Secret key for application (use AWS Secrets Manager in production)"
  type        = string
  sensitive   = true
  default     = ""
}

variable "tags" {
  description = "Tags to apply to all resources"
  type        = map(string)
  default = {
    Project     = "FinAtlas"
    ManagedBy   = "Terraform"
  }
}

