provider "aws" {
  region = "ap-northeast-1"
}

# State保存用S3バケット
resource "aws_s3_bucket" "tfstate_storage" {
  bucket = var.state_bucket_name
  
  lifecycle {
    prevent_destroy = true
  }
}

# (versioning設定はそのまま)
resource "aws_s3_bucket_versioning" "tfstate_versioning" {
  bucket = aws_s3_bucket.tfstate_storage.id
  versioning_configuration {
    status = "Enabled"
  }
}

# ロック制御用DynamoDB
resource "aws_dynamodb_table" "tfstate_lock" {
  name           = var.state_lock_table_name
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "LockID"

  attribute {
    name = "LockID"
    type = "S"
  }
}