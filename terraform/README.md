# Terraform Configuration for FinAtlas AWS Deployment

This directory contains Terraform modules to deploy FinAtlas to AWS.

## Structure

```
terraform/
├── main.tf              # Main Terraform configuration
├── variables.tf         # Input variables
├── outputs.tf          # Output values
├── terraform.tfvars.example  # Example variables file
└── modules/
    ├── lambda-backend/  # Lambda function module
    ├── api-gateway/     # API Gateway module
    ├── dynamodb/        # DynamoDB module
    └── frontend/        # S3 + CloudFront module
```

## Quick Start

1. **Copy and configure variables:**
   ```bash
   cp terraform.tfvars.example terraform.tfvars
   # Edit terraform.tfvars with your values
   ```

2. **Initialize Terraform:**
   ```bash
   terraform init
   ```

3. **Review the plan:**
   ```bash
   terraform plan
   ```

4. **Apply the configuration:**
   ```bash
   terraform apply
   ```

5. **Get outputs:**
   ```bash
   terraform output
   ```

## Modules

### Lambda Backend

Deploys the FastAPI backend as a Lambda function.

**Requirements:**
- Lambda deployment package ZIP file
- Lambda layer ZIP file (optional)

**Features:**
- Auto-scaling Lambda function
- VPC support (optional)
- CloudWatch logging
- IAM roles and policies

### API Gateway

Creates HTTP API Gateway for the Lambda function.

**Features:**
- REST API endpoints
- CORS configuration
- Lambda integration
- CloudWatch logging

### DynamoDB

Creates DynamoDB table for knowledge base storage.

**Features:**
- Pay-per-request billing
- Global secondary indexes
- Automatic scaling

### Frontend

Deploys React frontend to S3 and CloudFront.

**Features:**
- S3 bucket for static files
- CloudFront distribution
- Custom error pages for SPA
- HTTPS enabled

## Variables

See `terraform.tfvars.example` for all available variables.

Key variables:
- `project_name`: Project identifier
- `environment`: Environment name (dev, staging, prod)
- `aws_region`: AWS region
- `ollama_base_url`: URL for Ollama service (required)
- `secret_key`: Application secret key

## Outputs

After deployment:
- `api_gateway_url`: API endpoint URL
- `frontend_url`: CloudFront URL for frontend
- `lambda_function_name`: Lambda function name
- `dynamodb_table_name`: DynamoDB table name
- `s3_bucket_name`: S3 bucket name

## State Management

By default, Terraform uses local state. For team collaboration, configure S3 backend in `main.tf`:

```hcl
backend "s3" {
  bucket = "your-terraform-state-bucket"
  key    = "finatlas/terraform.tfstate"
  region = "us-east-1"
}
```

## Additional Resources

See `../deploy/README.md` for detailed deployment instructions.

