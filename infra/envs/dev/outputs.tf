output "dynamodb_table_name" {
  value       = module.dynamodb.table_name
  description = "実際に作成されたDynamoDBのテーブル名"
}

output "lambda_function_name" {
  value       = module.lambda.function_name
  description = "実際に作成されたLambda関数の名前"
}

output "sns_topic_name" {
  value       = module.sns.topic_name
  description = "実際に作成されたSNSトピックの名前"
}

output "summarizer_schedule_name" {
  value       = module.eventbridge.event_rule_name
  description = "実際に作成されたEventBridgeルールの名前"
}