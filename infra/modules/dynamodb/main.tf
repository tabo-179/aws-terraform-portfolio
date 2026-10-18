resource "aws_dynamodb_table" "this" {
  name         = var.table_name
  billing_mode = "PAY_PER_REQUEST" # 無料枠・コスト優先
  hash_key     = "article_id"      # 記事IDをキーにする

  attribute {
    name = "article_id"
    type = "S"
  }

  # TTL用の列を定義して有効にする（値はアプリ側からデータ保存時にUnixタイムスタンプでセットする）
  ttl {
    attribute_name = "expires_at"
    enabled        = true
  }
}
