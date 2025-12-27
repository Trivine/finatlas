# DynamoDB table for knowledge base storage
resource "aws_dynamodb_table" "knowledge_base" {
  name           = "${var.project_name}-${var.environment}-knowledge-base"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "document_id"

  attribute {
    name = "document_id"
    type = "S"
  }

  attribute {
    name = "category"
    type = "S"
  }

  attribute {
    name = "title"
    type = "S"
  }

  global_secondary_index {
    name            = "category-index"
    hash_key        = "category"
    projection_type = "ALL"
  }

  global_secondary_index {
    name            = "title-index"
    hash_key        = "title"
    projection_type = "ALL"
  }

  tags = merge(var.tags, {
    Name = "${var.project_name}-${var.environment}-knowledge-base"
  })
}

