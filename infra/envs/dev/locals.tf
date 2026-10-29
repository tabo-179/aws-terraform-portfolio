locals {
  # 命名規則：[プロジェクト名]-[環境] (すべて小文字)
  name_prefix = lower("${var.project_name}-${var.environment}")

  # 各リソースの物理名を自動組み立て
  dynamodb_table_name  = "${local.name_prefix}-articles"
  lambda_function_name = "${local.name_prefix}-summarizer"
  sns_topic_name       = "${local.name_prefix}-notification"
  # SSM用の物理リソース名
  ssm_slack_webhook_url_name = "${local.name_prefix}/slack-webhook-url"
  ssm_error_mail_to_name     = "${local.name_prefix}/error-email-to"

  # 共通タグ
  common_tags = {
    Project     = var.project_name
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}
