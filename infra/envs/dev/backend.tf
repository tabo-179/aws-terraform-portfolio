terraform {
  backend "s3" {
    bucket         = "tech-brief-dev-tfstate"
    key            = "dev/terraform.tfstate"
    region         = "ap-northeast-1"
    dynamodb_table = "tech-brief-dev-tfstate-lock"
    encrypt        = true
    profile        = "sso-admin" # ここが認証に必要！
  }
}
