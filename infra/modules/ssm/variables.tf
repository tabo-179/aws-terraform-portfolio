variable "ssm_parameter_name_slack_webhook" {
  description = "「Slack通知用のIncoming Webhook URL」のパラメータストアのリソース名"
  type        = string
  sensitive   = true
}

variable "ssm_parameter_value_slack_webhook" {
  description = "「Slack通知用のIncoming Webhook URL」のパラメータストアの値"
  type        = string
  sensitive   = true
}

variable "ssm_parameter_name_error_mail_to" {
  description = "「エラーメールの送信先メールアドレス」のパラメータストアのリソース名"
  type        = string
  sensitive   = true
}

variable "ssm_parameter_value_error_mail_to" {
  description = "「エラーメールの送信先メールアドレス」のパラメータストアの値"
  type        = string
  sensitive   = true
}
