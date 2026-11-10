# 1. 基本設定
variable "project_name" {
  description = "プロジェクト名"
  type        = string
}

variable "environment" {
  description = "環境名 (dev / prod)"
  type        = string
}

variable "lambda_environment" {
  type        = string
  description = "lambdaの実行環境を示す変数（ローカル=local, AWS環境=aws）"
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
  default     = 128
}

variable "lambda_timeout" {
  description = "Lambda関数のタイムアウト秒数"
  type        = number
  default     = 30
}

variable "log_retention_days" {
  description = "CloudWatch Logsの保持期間"
  type        = number
  default     = 7
}

variable "dynamodb_ttl_days" {
  description = "DynamoDBに保存するデータの有効期限（日数）"
  type        = number
  default     = 30
}

variable "ai_model_id" {
  description = "Amazon Bedrockで使用するAIモデルのID"
  type        = string
  default     = "anthropic.claude-3-haiku-20240307-v1:0"
}

variable "summary_enabled" {
  description = "要約機能のオン／オフ"
  type        = bool
  default     = false
}

# SNS
variable "notification_email" {
  type      = string
  sensitive = true
}

# AWS Systems Manager（SSM）
variable "slack_webhook_url" {
  type      = string
  sensitive = true
}

# TODO: SNSを使ってもまだ必要かどうか考慮する
variable "error_mail_to" {
  type      = string
  sensitive = true
}

# 5. アプリケーション設定
variable "target_tags" {
  description = "記事取得の対象となるタグのリスト"
  type        = list(string)
}

variable "log_level" {
  type        = string
  description = "ログ出力レベル下限（DEBUG, INFO, WARNING, ERROR, CRITICAL、デフォルトではINFO）"
}

variable "max_pages_to_fetch" {
  type        = number
  description = "記事の取得時に何ページ目まで見るか（API仕様でのper_pageの最大値は100）"
}

variable "tag_str" {
  type        = string
  description = "記事取得に使うタグのID"
}

variable "error_email_subject" {
  type        = string
  description = "【自動通知】Slack通知エラーおよび処理失敗のお知らせ"
}

variable "enable_summary" {
  type        = bool
  description = "要約機能のオンオフ（trueの場合のみ要約実施）"
}

variable "max_articles_to_post" {
  type        = number
  description = "Slackに投稿する記事の最大件数"
}

variable "process_max_retries" {
  type        = number
  description = "処理自体がエラーだった際のリトライ回数"
}

variable "api_max_retries" {
  type        = number
  description = "記事取得APIのリトライ回数"
}

variable "slack_max_retries" {
  type        = number
  description = "Slack送信失敗時の最大リトライ回数"
}

variable "slack_timeout" {
  type        = number
  description = "Slack API からレスポンスが返ってくるのを待つ最大時間（秒）"
}

variable "slack_retry_interval" {
  type        = number
  description = "Slack送信リトライ時のインターバル時間（秒）"
}
