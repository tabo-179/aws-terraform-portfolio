resource "aws_dynamodb_table" "this" {
  name         = var.table_name
  billing_mode = "PAY_PER_REQUEST" # 無料枠・コスト優先
  hash_key     = "link"            # 記事URLをキーにする

  attribute {
    name = "link"
    type = "S"
  }

  # 1週間で自動削除（コスト・容量節約）
  ttl {
    attribute_name = "expires_at"
    enabled        = true
  }

  tags = var.tags
}
