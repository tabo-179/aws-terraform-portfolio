terraform {
  backend "s3" {
    bucket         = "tech-brief-dev-tfstate" # stateバケットは共通でOK
    key            = "prod/terraform.tfstate"
    region         = "ap-northeast-1"
    dynamodb_table = "tech-brief-dev-tfstate-lock"
    encrypt        = true
    profile        = "sso-admin" # ここが認証に必要！
  }
}
