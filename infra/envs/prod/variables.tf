# ==========================================
# 変数定義 (variables.tf)
# ==========================================

# 1. 基本設定
variable "project_name" {
  description = "プロジェクト名。リソースの命名に使用します。"
  type        = string
}

variable "environment" {
  description = "環境名 (dev / prod)"
  type        = string
}

# 2. 通知設定
variable "slack_webhook_url" {
  description = "Slack通知用のIncoming Webhook URL"
  type        = string
  sensitive   = true # ログに値が表示されないようにする重要な設定
}

# 3. 実行スケジュール設定
variable "schedule_expression" {
  description = "EventBridgeの実行スケジュール (cron形式)"
  type        = string
}

# 4. リソーススペック・AI設定
variable "lambda_memory_size" {
  description = "Lambda関数のメモリサイズ"
  type        = number
}

variable "log_retention_days" {
  description = "CloudWatch Logsの保持期間"
  type        = number
}

variable "ai_model_id" {
  description = "Amazon Bedrockで使用するAIモデルのID"
  type        = string
}

# 5. アプリケーション設定
variable "target_tags" {
  description = "記事取得の対象となるタグのリスト"
  type        = list(string)
}