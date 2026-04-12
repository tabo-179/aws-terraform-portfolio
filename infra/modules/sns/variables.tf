variable "topic_name" {
  type        = string
  description = "SNSトピックの物理名"
}

variable "tags" {
  type = map(string)
}
