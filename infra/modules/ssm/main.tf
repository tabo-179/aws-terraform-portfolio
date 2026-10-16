resource "aws_ssm_parameter" "ssm_resource_slack_webhook_url" {
  name        = "/${var.ssm_parameter_name_slack_webhook}" # AWS上で実際に登録するパラメータ名（先頭に / が必要）
  description = "Slack通知用のIncoming Webhook URL"
  type        = "SecureString"
  value       = var.ssm_parameter_value_slack_webhook # 同じフォルダの変数定義を参照する
}

resource "aws_ssm_parameter" "ssm_resource_error_mail_to" {
  name        = "/${var.ssm_parameter_name_error_mail_to}"
  description = "エラーメールの送信先メールアドレス"
  type        = "SecureString"
  value       = var.ssm_parameter_value_error_mail_to
}