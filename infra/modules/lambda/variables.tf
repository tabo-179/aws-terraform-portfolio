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

variable "tags" {
  type = map(string)
}

variable "sns_topic_arn" {
  type        = string
  description = "通知先SNSのARN"
}
