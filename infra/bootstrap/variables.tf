variable "state_bucket_name" {
  description = "Terraform Stateを保存するS3バケット名"
  type        = string
}

variable "state_lock_table_name" {
  description = "Terraform StateをロックするDynamoDBテーブル名"
  type        = string
}