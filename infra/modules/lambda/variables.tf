variable "function_name" {
  type        = string
  description = "Lambda関数の物理名"
}

variable "environment" {
  type        = string
  description = "今の環境そのものを示す変数（開発=dev, 本番=prod）"
}

variable "lambda_environment" {
  type        = string
  description = "lambdaの実行環境を示す変数（ローカル=local, AWS環境=aws）"
}

variable "project_name" {
  type = string
}

variable "memory_size" {
  type = number
}

variable "timeout" {
  type = number
}

variable "ai_model_id" {
  type = string
}

variable "summary_enabled" {
  description = "要約機能のオン／オフ"
  type        = string
}

variable "ssm_slack_webhook_url_name" {
  description = "「Slack通知用のIncoming Webhook URL」のパラメータストアのリソース名"
  type        = string
  sensitive   = true
}

variable "ssm_error_mail_to_name" {
  description = "「エラーメールの送信先メールアドレス」のパラメータストアのリソース名"
  type        = string
  sensitive   = true
}

variable "sns_topic_arn" {
  type        = string
  description = "通知先SNSのARN"
}

variable "dynamodb_table_arn" {
  type        = string
  description = "DynamoDBのテーブルARN（IAMポリシー用）"
}

variable "dynamodb_table_name" {
  type        = string
  default     = "articles"
  description = "DynamoDBのテーブル名（環境変数用）"
}

variable "dynamodb_ttl_days" {
  type        = number
  default     = 30
  description = "DynamoDBに保存するデータの有効期限（日数）"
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