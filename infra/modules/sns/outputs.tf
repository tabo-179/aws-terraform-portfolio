output "topic_arn" {
  value       = aws_sns_topic.this.arn
  description = "SNSトピックのARN（Lambdaの環境変数や権限付与で使用）"
}
