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

# ：S3のサーバー側暗号化設定
resource "aws_s3_bucket_server_side_encryption_configuration" "tfstate_storage_crypto" {
  bucket = aws_s3_bucket.tfstate_storage.id

  rule {
    apply_server_side_encryption_by_default {
      # KMSを使えという警告をあえて無視する設定
      #tfsec:ignore:aws-s3-encryption-customer-key
      sse_algorithm = "AES256"
    }
  }
}

# バケットを全世界公開から守る設定
resource "aws_s3_bucket_public_access_block" "tfstate_storage_block" {
  bucket                  = aws_s3_bucket.tfstate_storage.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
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
  name         = var.state_lock_table_name
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "LockID"

  # 特定のルール(ID)をあえて無視する設定
  #tfsec:ignore:aws-dynamodb-table-customer-key
  server_side_encryption {
    enabled = true
  }

  # ポイントインタイムリカバリを有効化
  point_in_time_recovery {
    enabled = true
  }

  attribute {
    name = "LockID"
    type = "S"
  }
}
