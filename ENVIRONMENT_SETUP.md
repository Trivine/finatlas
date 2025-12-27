# Environment Setup Guide

This guide explains how to set up and manage separate dev and prod AWS environments for FinAtlas.

## Overview

The project now supports separate environments with:
- ✅ Separate Terraform configurations (`terraform/envs/dev/` and `terraform/envs/prod/`)
- ✅ Separate variable files (`terraform.tfvars` per environment)
- ✅ Centralized AWS settings module
- ✅ Environment-specific deployment scripts

## Directory Structure

```
terraform/
├── envs/
│   ├── dev/
│   │   ├── main.tf                    # Dev environment config
│   │   ├── outputs.tf                 # Dev outputs
│   │   ├── terraform.tfvars          # Dev variables (not in git)
│   │   └── terraform.tfvars.example  # Example variables
│   └── prod/
│       ├── main.tf                    # Prod environment config
│       ├── outputs.tf                 # Prod outputs
│       ├── terraform.tfvars          # Prod variables (not in git)
│       └── terraform.tfvars.example  # Example variables
├── modules/
│   ├── aws-settings/                  # Centralized AWS settings
│   ├── lambda-backend/
│   ├── api-gateway/
│   ├── dynamodb/
│   └── frontend/
├── aws_settings.tf                    # AWS settings (backward compat)
├── main.tf                            # Root config (backward compat)
└── variables.tf                       # Root variables
```

## Quick Start

### Deploy to Development

```bash
cd deploy
./deploy-env.sh dev
```

### Deploy to Production

```bash
cd deploy
./deploy-env.sh prod
```

## Setting Up Development Environment

### 1. Configure Variables

```bash
cd terraform/envs/dev
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars`:
```hcl
project_name = "finatlas"
environment  = "dev"
aws_region   = "us-east-1"

lambda_timeout = 900
lambda_memory  = 512  # Lower for dev (cost savings)

ollama_model    = "llama3.2"
ollama_base_url = "https://your-ollama-instance.com"  # Public URL for dev

chroma_db_path = "/tmp/chroma_db"
secret_key     = "dev-secret-key-change-this"
```

### 2. Deploy

```bash
# Using automated script (recommended)
cd deploy
./deploy-env.sh dev

# OR manually
cd terraform/envs/dev
terraform init
terraform plan
terraform apply
```

## Setting Up Production Environment

### 1. Configure Variables

```bash
cd terraform/envs/prod
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars`:
```hcl
project_name = "finatlas"
environment  = "prod"
aws_region   = "us-east-1"

lambda_timeout = 900
lambda_memory  = 1024  # Higher for production

# VPC configuration for secure Ollama access
vpc_id = "vpc-xxx"
vpc_subnet_ids = ["subnet-xxx", "subnet-yyy"]
ollama_base_url = "http://10.0.1.100:11434"  # Private IP

chroma_db_path = "/tmp/chroma_db"
secret_key     = ""  # Use AWS Secrets Manager (leave empty)
```

### 2. Set Up S3 Backend (Recommended)

```bash
# Create S3 bucket for Terraform state
aws s3 mb s3://your-terraform-state-bucket
aws s3api put-bucket-versioning \
    --bucket your-terraform-state-bucket \
    --versioning-configuration Status=Enabled

# Create DynamoDB table for state locking
aws dynamodb create-table \
    --table-name terraform-state-lock \
    --attribute-definitions AttributeName=LockID,AttributeType=S \
    --key-schema AttributeName=LockID,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST
```

### 3. Initialize with S3 Backend

```bash
cd terraform/envs/prod
terraform init \
    -backend-config="bucket=your-terraform-state-bucket" \
    -backend-config="key=finatlas/prod/terraform.tfstate" \
    -backend-config="region=us-east-1" \
    -backend-config="dynamodb_table=terraform-state-lock"
```

### 4. Deploy

```bash
# Using automated script
cd deploy
./deploy-env.sh prod

# OR manually
cd terraform/envs/prod
terraform plan
terraform apply
```

## AWS Settings Module

AWS-specific settings are centralized in `terraform/modules/aws-settings/`:
- Provider configuration
- Default tags (applied to all resources)
- AWS account/region information

This ensures consistency across environments.

## Environment Differences

| Feature | Development | Production |
|---------|-------------|------------|
| **Lambda Memory** | 512 MB | 1024 MB |
| **Terraform State** | Local | S3 Backend |
| **Ollama** | Public URL | VPC with Private IP |
| **Secrets** | Simple values | AWS Secrets Manager |
| **VPC** | Optional | Required |
| **Log Retention** | 1 day | 1 day |
| **Tags** | Basic | Comprehensive |

## Managing Secrets

### Development

Use simple values in `terraform.tfvars`:
```hcl
secret_key = "dev-secret-key"
```

### Production

1. **Store in AWS Secrets Manager**:
   ```bash
   aws secretsmanager create-secret \
     --name finatlas-prod-secrets \
     --secret-string '{"secret_key":"your-production-secret","ollama_url":"..."}'
   ```

2. **Retrieve in code** (update Lambda code):
   ```python
   import boto3
   import json
   import os
   
   def get_secret():
       secret_name = os.environ.get('SECRET_NAME', 'finatlas-prod-secrets')
       secrets_client = boto3.client('secretsmanager')
       secret = secrets_client.get_secret_value(SecretId=secret_name)
       return json.loads(secret['SecretString'])
   ```

3. **Grant Lambda permission** (add to IAM policy)

## Switching Between Environments

### Using Deployment Script

```bash
# Deploy to dev
./deploy/deploy-env.sh dev

# Deploy to prod
./deploy/deploy-env.sh prod
```

### Manual Switching

```bash
# Work with dev
cd terraform/envs/dev
terraform plan
terraform apply

# Work with prod
cd terraform/envs/prod
terraform plan
terraform apply
```

## Outputs

Each environment has its own outputs:

```bash
# Dev outputs
cd terraform/envs/dev
terraform output

# Prod outputs
cd terraform/envs/prod
terraform output
```

## Best Practices

1. ✅ **Always use separate environments** - Never mix dev and prod
2. ✅ **Use S3 backend for production** - Safe, shared state
3. ✅ **Never commit secrets** - Use AWS Secrets Manager
4. ✅ **Test in dev first** - Always test changes in dev before prod
5. ✅ **Review plans** - Especially for production
6. ✅ **Use VPC for production** - Security best practice
7. ✅ **Tag resources** - Helps with cost tracking
8. ✅ **Document changes** - Keep infrastructure changes documented

## Troubleshooting

### Module Not Found
- Make sure you're in the correct directory: `terraform/envs/{dev|prod}`
- Run `terraform init` to download modules

### Backend Configuration Error
- For prod: Configure S3 backend during `terraform init`
- For dev: Local backend works automatically

### Variable Not Set
- Check that `terraform.tfvars` exists in the environment directory
- Verify variable names match

## Next Steps

1. ✅ Set up dev environment
2. ✅ Set up prod environment
3. ✅ Configure CI/CD for automatic dev deployments
4. ✅ Set up production deployment approval process
5. ✅ Configure monitoring per environment
6. ✅ Set up cost alerts per environment

