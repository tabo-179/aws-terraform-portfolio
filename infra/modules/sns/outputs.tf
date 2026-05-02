output "topic_arn" {
  value       = aws_sns_topic.this.arn
  description = "SNSトピックのARN（Lambdaからの送信権限設定用）"
}

output "topic_name" {
  value       = aws_sns_topic.this.name
  description = "SNSトピックの名前（目視・確認用）"
}