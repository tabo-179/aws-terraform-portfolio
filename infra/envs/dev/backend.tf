terraform {
  backend "s3" {
    bucket         = "tech-brief-dev-tfstate"      # あなたが作ったバケット名
    key            = "dev/terraform.tfstate"       # S3内の保存パス
    region         = "ap-northeast-1"
    dynamodb_table = "tech-brief-dev-tfstate-lock" # あなたが作ったテーブル名
    encrypt        = true
  }
}