# SNSトピック
resource "aws_sns_topic" "this" {
  name = var.topic_name
}

# SNS Subscription
resource "aws_sns_topic_subscription" "send_to_email_subscription" {
  topic_arn = aws_sns_topic.this.arn
  protocol  = "email"
  endpoint  = var.notification_email
}