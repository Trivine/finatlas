# Development Environment

This directory contains the Terraform configuration for the **development** environment.

## Quick Start

1. Copy example variables:
   ```bash
   cp terraform.tfvars.example terraform.tfvars
   ```

2. Edit `terraform.tfvars` with your dev values

3. Deploy:
   ```bash
   terraform init
   terraform plan
   terraform apply
   ```

   Or use the automated script:
   ```bash
   cd ../../../deploy
   ./deploy-env.sh dev
   ```

## Configuration

See `terraform.tfvars.example` for available variables.

Key settings for dev:
- Lower Lambda memory (512MB) - cost savings
- Local Terraform state - simpler setup
- Public Ollama URL acceptable - easier testing
- Simple secrets - okay for development

## Documentation

- Main guide: `../../ENVIRONMENTS.md`
- Setup guide: `../../../ENVIRONMENT_SETUP.md`
