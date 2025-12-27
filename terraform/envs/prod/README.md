# Production Environment

This directory contains the Terraform configuration for the **production** environment.

## Quick Start

1. Copy example variables:
   ```bash
   cp terraform.tfvars.example terraform.tfvars
   ```

2. Edit `terraform.tfvars` with your prod values (IMPORTANT: use secure values!)

3. Set up S3 backend (recommended):
   ```bash
   terraform init \
     -backend-config="bucket=your-terraform-state-bucket" \
     -backend-config="key=finatlas/prod/terraform.tfstate" \
     -backend-config="region=us-east-1" \
     -backend-config="dynamodb_table=terraform-state-lock"
   ```

4. Deploy:
   ```bash
   terraform plan
   terraform apply
   ```

   Or use the automated script:
   ```bash
   cd ../../../deploy
   ./deploy-env.sh prod
   ```

## Configuration

See `terraform.tfvars.example` for available variables.

Key settings for prod:
- Higher Lambda memory (1024MB) - better performance
- S3 backend for Terraform state - safe, shared state
- VPC configuration required - security
- AWS Secrets Manager for secrets - security
- Enhanced monitoring - production requirements

## Security Checklist

- [ ] Use AWS Secrets Manager for secrets
- [ ] Configure VPC for Ollama instance
- [ ] Use private IPs, not public URLs
- [ ] Enable CloudWatch logging
- [ ] Set up CloudWatch alarms
- [ ] Review IAM permissions
- [ ] Enable WAF if needed
- [ ] Set up backup strategy

## Documentation

- Main guide: `../../ENVIRONMENTS.md`
- Setup guide: `../../../ENVIRONMENT_SETUP.md`
