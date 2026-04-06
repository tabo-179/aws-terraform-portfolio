provider "aws" {
  region = "ap-northeast-1"
}

# State保存用S3バケット
resource "aws_s3_bucket" "tfstate_storage" {
  bucket = "tech-brief-dev-tfstate" # 物理名：ハイフン
  
  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_s3_bucket_versioning" "tfstate_versioning" {
  bucket = aws_s3_bucket.tfstate_storage.id
  versioning_configuration {
    status = "Enabled"
  }
}

# ロック制御用DynamoDB
resource "aws_dynamodb_table" "tfstate_lock" {
  name           = "tech-brief-dev-tfstate-lock"
  billing_mode   = "PAY_PER_REQUEST" # 無料枠・コスト意識
  hash_key       = "LockID"

  attribute {
    name = "LockID"
    type = "S"
  }
}