# 変数の定義。実際の代入は「terraform.tfvars」で行う
variable "slack_webhook_url" {
  description = "Slack通知用のIncoming Webhook URL"
  type        = string
  sensitive   = true
}

variable "error_mail_to" {
  description = "エラーメールの送信先メールアドレス"
  type        = string
  sensitive   = true
}