# AWS Settings Module
# This module provides AWS account and region information
# Note: Provider configuration is done at the environment level

# Get current AWS account and region information
data "aws_caller_identity" "current" {}
data "aws_region" "current" {}

