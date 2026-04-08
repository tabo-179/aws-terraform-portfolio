output "dynamodb_table_name" {
  value       = local.dynamodb_table_name
  description = "DynamoDBのテーブル名"
}

output "lambda_function_name" {
  value       = local.lambda_function_name
  description = "Lambda関数の名前"
}

output "sns_topic_name" {
  value       = local.sns_topic_name
  description = "SNSトピックの名前"
}
