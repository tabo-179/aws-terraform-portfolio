output "event_rule_arn" {
  value       = aws_cloudwatch_event_rule.this.arn
  description = "作成されたEventBridgeルールのARN"
}

output "event_rule_name" {
  value       = aws_cloudwatch_event_rule.this.name
  description = "作成されたEventBridgeルールの名前"
}