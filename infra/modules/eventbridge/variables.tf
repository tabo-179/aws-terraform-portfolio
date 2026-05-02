variable "lambda_function_arn" {
  type        = string
  description = "実行対象となるLambda関数のARN"
}

variable "lambda_function_name" {
  type        = string
  description = "権限付与設定（aws_lambda_permission）で使用するLambda関数名"
}

variable "schedule_expression" {
  type        = string
  default     = "rate(1 hour)" # デフォルトは1時間おき
  description = "EventBridgeの実行スケジュール（cron形式またはrate形式）"
}