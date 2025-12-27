# Environment Management Guide

This document explains how to manage multiple AWS environments (dev, prod) for FinAtlas.

## Overview

The Terraform configuration is organized into separate environment directories:
- `terraform/envs/dev/` - Development environment
- `terraform/envs/prod/` - Production environment

Each environment has:
- Separate Terraform state
- Separate configuration files
- Separate variable files
- Isolated AWS resources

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

## Environment Configuration

### Development Environment

**Purpose**: Testing, development, experimentation

**Configuration** (`terraform/envs/dev/terraform.tfvars`):
```hcl
environment  = "dev"
aws_region   = "us-east-1"
lambda_memory = 512      # Lower memory for cost savings
lambda_timeout = 900     # 15 minutes

# Ollama - can use public URL for testing
ollama_base_url = "https://dev-ollama.example.com"

# Secrets - can use simple values for dev
secret_key = "dev-secret-key"
```

**Characteristics**:
- Lower resource allocation (cost optimization)
- Local Terraform state
- Public Ollama URL acceptable
- Simplified security for testing

### Production Environment

**Purpose**: Live production system

**Configuration** (`terraform/envs/prod/terraform.tfvars`):
```hcl
environment  = "prod"
aws_region   = "us-east-1"
lambda_memory = 1024     # Higher memory for performance
lambda_timeout = 900     # 15 minutes

# Ollama - MUST use VPC with private instance
vpc_id = "vpc-xxx"
vpc_subnet_ids = ["subnet-xxx", "subnet-yyy"]
ollama_base_url = "http://10.0.1.100:11434"  # Private IP

# Secrets - use AWS Secrets Manager
secret_key = ""  # Retrieve from Secrets Manager
```

**Characteristics**:
- Higher resource allocation (performance)
- S3 backend for Terraform state
- VPC with private Ollama
- AWS Secrets Manager for secrets
- Enhanced monitoring and logging

## Setting Up Environments

### 1. Development Setup

```bash
# Navigate to dev directory
cd terraform/envs/dev

# Copy example variables
cp terraform.tfvars.example terraform.tfvars

# Edit variables
nano terraform.tfvars  # or your preferred editor

# Initialize Terraform
terraform init

# Review plan
terraform plan

# Deploy
terraform apply
```

### 2. Production Setup

```bash
# Navigate to prod directory
cd terraform/envs/prod

# Copy example variables
cp terraform.tfvars.example terraform.tfvars

# Edit variables (IMPORTANT: use secure values)
nano terraform.tfvars

# Create S3 bucket for Terraform state (if not exists)
aws s3 mb s3://your-terraform-state-bucket
aws s3api put-bucket-versioning \
    --bucket your-terraform-state-bucket \
    --versioning-configuration Status=Enabled

# Create DynamoDB table for state locking (optional but recommended)
aws dynamodb create-table \
    --table-name terraform-state-lock \
    --attribute-definitions AttributeName=LockID,AttributeType=S \
    --key-schema AttributeName=LockID,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST

# Initialize Terraform with S3 backend
terraform init \
    -backend-config="bucket=your-terraform-state-bucket" \
    -backend-config="key=finatlas/prod/terraform.tfstate" \
    -backend-config="region=us-east-1" \
    -backend-config="dynamodb_table=terraform-state-lock"

# Review plan
terraform plan

# Deploy
terraform apply
```

## Using Deployment Scripts

### Automated Deployment

The `deploy/deploy-env.sh` script automates the entire deployment process:

```bash
# Deploy to dev
./deploy/deploy-env.sh dev

# Deploy to prod
./deploy/deploy-env.sh prod
```

This script:
1. Checks prerequisites
2. Packages Lambda
3. Builds frontend
4. Initializes Terraform
5. Plans deployment
6. Applies infrastructure
7. Deploys frontend
8. Invalidates CloudFront cache

## AWS Settings Module

AWS-specific settings are centralized in `terraform/modules/aws-settings/`:
- Provider configuration
- Default tags (applied to all resources)
- AWS account/region information
- Common AWS configurations

This ensures consistency across environments while allowing environment-specific overrides.

## Environment Isolation

Resources are isolated by:
1. **Naming**: Resources include environment name (e.g., `finatlas-dev-backend`, `finatlas-prod-backend`)
2. **Tags**: All resources tagged with `Environment=dev` or `Environment=prod`
3. **Separate State**: Each environment has its own Terraform state file
4. **Separate VPCs**: Production uses VPC, dev can use public access

## Managing Secrets

### Development
```hcl
secret_key = "dev-secret-key"  # Simple value, okay for dev
```

### Production
1. **Store in AWS Secrets Manager**:
   ```bash
   aws secretsmanager create-secret \
     --name finatlas-prod-secrets \
     --secret-string '{"secret_key":"your-production-secret"}'
   ```

2. **Retrieve in Lambda code**:
   ```python
   import boto3
   import json
   
   secrets_client = boto3.client('secretsmanager')
   secret = secrets_client.get_secret_value(SecretId='finatlas-prod-secrets')
   secrets = json.loads(secret['SecretString'])
   secret_key = secrets['secret_key']
   ```

3. **Grant Lambda permission**:
   Add to Lambda IAM policy:
   ```json
   {
     "Effect": "Allow",
     "Action": "secretsmanager:GetSecretValue",
     "Resource": "arn:aws:secretsmanager:*:*:secret:finatlas-prod-secrets*"
   }
   ```

## Switching Between Environments

To work with different environments:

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

Or use the deployment script:
```bash
./deploy/deploy-env.sh dev   # Deploys to dev
./deploy/deploy-env.sh prod  # Deploys to prod
```

## Outputs

Each environment outputs its own URLs and resource names:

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
4. ✅ **Tag everything** - Helps with cost tracking and management
5. ✅ **Review plans before apply** - Especially for production
6. ✅ **Use VPC for production** - Security best practice
7. ✅ **Test in dev first** - Always test changes in dev before prod
8. ✅ **Document changes** - Keep changelog for infrastructure changes

## Troubleshooting

### "Module not found"
- Make sure you're in the correct directory: `terraform/envs/{dev|prod}`
- Run `terraform init` to download modules

### "Backend configuration error"
- For prod, configure S3 backend during `terraform init`
- For dev, local backend should work automatically

### "Variable not set"
- Check that `terraform.tfvars` exists
- Verify variable names match in `main.tf`

### "Resource already exists"
- Resources are environment-specific, check you're in the right environment
- Use `terraform import` if needed

## Cost Optimization

### Development
- Lower Lambda memory (512MB)
- Shorter log retention (1 day)
- No provisioned concurrency
- Public Ollama (no VPC costs)

### Production
- Higher Lambda memory (1024MB) for performance
- Log retention (1 day)
- Consider provisioned concurrency
- VPC for security (increased costs but necessary)

## Next Steps

1. Set up both dev and prod environments
2. Configure CI/CD to deploy to dev automatically
3. Set up production deployment approval process
4. Configure monitoring and alerts per environment
5. Set up cost alerts per environment

