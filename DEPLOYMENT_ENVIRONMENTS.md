# Deployment Environments Guide

This guide explains how to deploy FinAtlas to separate dev and prod AWS environments.

## 🎯 Overview

The project now supports **separate dev and prod environments** with:
- ✅ Independent Terraform configurations
- ✅ Separate variable files
- ✅ Centralized AWS settings
- ✅ Environment-specific deployment scripts

## 📁 Structure

```
terraform/
├── envs/
│   ├── dev/                    # Development environment
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   ├── outputs.tf
│   │   └── terraform.tfvars.example
│   └── prod/                   # Production environment
│       ├── main.tf
│       ├── variables.tf
│       ├── outputs.tf
│       └── terraform.tfvars.example
└── modules/                    # Shared modules
    ├── aws-settings/           # Centralized AWS config
    ├── lambda-backend/
    ├── api-gateway/
    ├── dynamodb/
    └── frontend/
```

## 🚀 Quick Deployment

### Development
```bash
cd deploy
./deploy-env.sh dev
```

### Production
```bash
cd deploy
./deploy-env.sh prod
```

## ⚙️ Configuration

### Development Environment

1. **Create configuration**:
   ```bash
   cd terraform/envs/dev
   cp terraform.tfvars.example terraform.tfvars
   ```

2. **Edit `terraform.tfvars`**:
   ```hcl
   project_name = "finatlas"
   environment  = "dev"
   aws_region   = "us-east-1"
   
   lambda_memory  = 512    # Lower for cost savings
   lambda_timeout = 900
   
   ollama_base_url = "https://dev-ollama.example.com"  # Public URL OK for dev
   secret_key      = "dev-secret-key"
   ```

3. **Deploy**:
   ```bash
   ./deploy/deploy-env.sh dev
   ```

### Production Environment

1. **Create configuration**:
   ```bash
   cd terraform/envs/prod
   cp terraform.tfvars.example terraform.tfvars
   ```

2. **Edit `terraform.tfvars`**:
   ```hcl
   project_name = "finatlas"
   environment  = "prod"
   aws_region   = "us-east-1"
   
   lambda_memory  = 1024   # Higher for performance
   lambda_timeout = 900
   
   # VPC configuration (required for production)
   vpc_id         = "vpc-xxx"
   vpc_subnet_ids = ["subnet-xxx", "subnet-yyy"]
   ollama_base_url = "http://10.0.1.100:11434"  # Private IP
   
   secret_key = ""  # Use AWS Secrets Manager
   ```

3. **Set up S3 backend** (recommended):
   ```bash
   # Create S3 bucket
   aws s3 mb s3://your-terraform-state-bucket
   
   # Create DynamoDB table for locking
   aws dynamodb create-table \
     --table-name terraform-state-lock \
     --attribute-definitions AttributeName=LockID,AttributeType=S \
     --key-schema AttributeName=LockID,KeyType=HASH \
     --billing-mode PAY_PER_REQUEST
   ```

4. **Initialize with backend**:
   ```bash
   cd terraform/envs/prod
   terraform init \
     -backend-config="bucket=your-terraform-state-bucket" \
     -backend-config="key=finatlas/prod/terraform.tfstate" \
     -backend-config="region=us-east-1" \
     -backend-config="dynamodb_table=terraform-state-lock"
   ```

5. **Deploy**:
   ```bash
   ./deploy/deploy-env.sh prod
   ```

## 🔑 AWS Settings

AWS-specific settings are centralized in `terraform/modules/aws-settings/`:
- Provider configuration
- Default tags
- Account/region information

This ensures consistency across environments.

## 📊 Environment Differences

| Feature | Development | Production |
|---------|-------------|------------|
| Lambda Memory | 512 MB | 1024 MB |
| State Backend | Local | S3 |
| Ollama | Public URL | VPC Private IP |
| Secrets | Simple values | AWS Secrets Manager |
| VPC | Optional | Required |
| Log Retention | 1 day | 1 day |

## 🔐 Secrets Management

### Development
Simple values in `terraform.tfvars`:
```hcl
secret_key = "dev-secret-key"
```

### Production
Use AWS Secrets Manager:
1. Store secrets in AWS Secrets Manager
2. Retrieve in Lambda code using boto3
3. Grant Lambda IAM permissions

## 📝 Best Practices

1. ✅ Always use separate environments
2. ✅ Use S3 backend for production
3. ✅ Never commit `terraform.tfvars`
4. ✅ Test in dev before deploying to prod
5. ✅ Use VPC for production Ollama
6. ✅ Use AWS Secrets Manager for production secrets
7. ✅ Review terraform plan before apply

## 🆘 Troubleshooting

See `terraform/ENVIRONMENTS.md` for detailed troubleshooting guide.

## 📚 Documentation

- **Environment Setup**: `ENVIRONMENT_SETUP.md`
- **Terraform Environments**: `terraform/ENVIRONMENTS.md`
- **AWS Deployment**: `deploy/AWS_DEPLOYMENT.md`
- **Quick Start**: `DEPLOYMENT_QUICKSTART.md`

