output "table_arn" {
  value = aws_dynamodb_table.this.arn # IAM設定や別のモジュールが裏側で使用
}

output "table_name" {
  value = aws_dynamodb_table.this.name # 環境変数設定などで使用
}