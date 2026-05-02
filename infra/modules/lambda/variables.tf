variable "function_name" {
  type        = string
  description = "Lambda関数の物理名"
}

variable "environment" {
  type = string
}

variable "project_name" {
  type = string
}

variable "memory_size" {
  type = number
}

variable "ai_model_id" {
  type = string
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
  description = "DynamoDBのテーブル名（環境変数用）"
}

variable "target_rss_url" {
  type        = string
  description = "取得対象のRSSフィードURL"
}

variable "summary_tone" {
  type        = string
  description = "AIによる要約のトーン設定"
}