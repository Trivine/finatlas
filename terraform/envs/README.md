# Environment-Specific Terraform Configurations

This directory contains separate Terraform configurations for different environments (dev, prod).

## Structure

```
terraform/envs/
├── dev/
│   ├── main.tf                 # Development environment configuration
│   ├── terraform.tfvars        # Development variables (not in git)
│   └── terraform.tfvars.example # Example variables
├── prod/
│   ├── main.tf                 # Production environment configuration
│   ├── terraform.tfvars        # Production variables (not in git)
│   └── terraform.tfvars.example # Example variables
└── README.md                   # This file
```

## Usage

### Development Environment

1. **Configure variables**:
   ```bash
   cd terraform/envs/dev
   cp terraform.tfvars.example terraform.tfvars
   # Edit terraform.tfvars with your dev values
   ```

2. **Deploy**:
   ```bash
   cd terraform/envs/dev
   terraform init
   terraform plan
   terraform apply
   ```

   Or use the automated script:
   ```bash
   cd deploy
   ./deploy-env.sh dev
   ```

### Production Environment

1. **Configure variables**:
   ```bash
   cd terraform/envs/prod
   cp terraform.tfvars.example terraform.tfvars
   # Edit terraform.tfvars with your prod values
   ```

2. **Configure S3 backend** (recommended for production):
   ```bash
   cd terraform/envs/prod
   terraform init \
     -backend-config="bucket=your-terraform-state-bucket" \
     -backend-config="key=finatlas/prod/terraform.tfstate" \
     -backend-config="region=us-east-1" \
     -backend-config="dynamodb_table=terraform-state-lock"
   ```

3. **Deploy**:
   ```bash
   terraform plan
   terraform apply
   ```

   Or use the automated script:
   ```bash
   cd deploy
   ./deploy-env.sh prod
   ```

## Environment Differences

### Development
- Lower Lambda memory (512MB) - cost optimization
- Local Terraform state (faster, simpler)
- Less strict security (for testing)
- 1 day log retention

### Production
- Higher Lambda memory (1024MB) - better performance
- S3 backend for Terraform state (shared, safe)
- VPC configuration for security
- AWS Secrets Manager for secrets
- 1 day log retention
- Additional monitoring and alerts

## Backend Configuration

### Development (Local)
Uses local backend:
```hcl
backend "local" {
  path = "terraform.tfstate"
}
```

### Production (S3)
Uses S3 backend:
```hcl
backend "s3" {
  bucket = "your-terraform-state-bucket"
  key    = "finatlas/prod/terraform.tfstate"
  region = "us-east-1"
  encrypt = true
  dynamodb_table = "terraform-state-lock"
}
```

## Variables

Each environment has its own `terraform.tfvars` file:
- `terraform/envs/dev/terraform.tfvars` - Development values
- `terraform/envs/prod/terraform.tfvars` - Production values

**Important**: These files are in `.gitignore` and should NOT be committed to git.

## AWS Settings

AWS-specific settings are centralized in `terraform/modules/aws-settings/`:
- Provider configuration
- Default tags
- AWS account/region information

## Migration from Root Directory

If you have existing Terraform state in `terraform/`, you can:

1. **Keep using root directory** - Works, but not recommended
2. **Migrate to environment directories**:
   ```bash
   # Export state from root
   cd terraform
   terraform state pull > state.json
   
   # Import to new environment
   cd envs/dev
   terraform init
   terraform state push ../state.json
   ```

## Best Practices

1. ✅ Always use separate environments (dev/prod)
2. ✅ Use S3 backend for production
3. ✅ Never commit `terraform.tfvars` to git
4. ✅ Use AWS Secrets Manager for production secrets
5. ✅ Use VPC for production Ollama instances
6. ✅ Tag all resources appropriately
7. ✅ Review terraform plan before apply
8. ✅ Use terraform workspace or separate directories (we use directories)

## Troubleshooting

### "Module not found" errors

Make sure you're running terraform from the correct directory:
- For dev: `cd terraform/envs/dev`
- For prod: `cd terraform/envs/prod`

### Backend configuration errors

For production, make sure S3 backend is configured before running `terraform init`.

### Variable file not found

Copy the example file:
```bash
cp terraform.tfvars.example terraform.tfvars
```

