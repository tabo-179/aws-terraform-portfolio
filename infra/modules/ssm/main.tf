
resource "aws_ssm_parameter" "slack_webhook_url" {
  name        = "/${var.slack_webhook_url}/SLACK_WEBHOOK_URL" # AWS上で実際に登録するパラメータ名
  description = "Slack通知用のIncoming Webhook URL"
  type        = "SecureString"
  value       = var.slack_webhook_url # 同じフォルダの変数定義を参照する
}

resource "aws_ssm_parameter" "error_mail_to" {
  name        = "/${var.slack_webhook_url}/ERROR_MAIL_TO"
  description = "エラーメールの送信先メールアドレス"
  type        = "SecureString"
  value       = var.error_mail_to
}