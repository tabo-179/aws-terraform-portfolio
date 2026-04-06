# IAM Identity Center 構築・移行手順

本プロジェクトでは、セキュアなマルチアカウント管理とログイン体験向上のため、従来の IAM ユーザー（アクセスキー）を廃止し、**IAM Identity Center (旧 AWS SSO)** による認証を採用します。

## 1. Identity Center の有効化
1. AWS コンソールで「IAM Identity Center」を検索。
2. **「有効にする」** ボタンをクリック（リージョン：`ap-northeast-1` 東京を選択）。
3. ダッシュボードにある **「AWS アクセスポータルの URL」** をコピーし、ブラウザのブックマークに登録してください。

## 2. ユーザーとグループの作成
1. **グループ**: `developers` グループを作成。
2. **ユーザー**: 自分と共同開発者の2名分を作成（メールアドレスを使用）。
3. **招待**: 届いた招待メールから、各自ログインパスワードを設定。
4. **追加**: 作成したユーザーを `developers` グループに追加。

## 3. 権限セット (Permission Sets) の作成
1. 「権限セット」→「権限セットを作成」をクリック。
2. 「定義済みの権限セット」を選択し、リストから **`AdministratorAccess`** を選択。
3. 名前を **`AdminAccess`** として保存。

## 4. AWS アカウントへの割り当て
1. 「AWS アカウント」メニューから、対象の AWS アカウントを選択。
2. 「ユーザーまたはグループを割り当て」をクリック。
3. `developers` グループを選択し、次の画面で `AdminAccess` 権限セットを選択して完了。

## 5. ローカル PC のセットアップ (CLI 設定)
ターミナル（VS Code または WSL/OS 側）で以下を実行します。

```bash
aws configure sso
```

対話形式の入力内容:

SSO session name: my-session

SSO start URL: （手順1でメモしたポータルURL）

SSO region: ap-northeast-1

（ブラウザが開くので承認ボタンを押す）

Default client Region: ap-northeast-1

Default output format: json

CLI profile name: sso-admin ★ここを統一するのが重要です

## 6. Terraform での記述例
プロジェクト内の provider.tf 等では、以下のプロファイル名を使用します。

```Terraform
provider "aws" {
  region  = "ap-northeast-1"
  profile = "sso-admin"
}
```

## 7. 既存 IAM ユーザーの無効化（重要）
Identity Center でのログインと Terraform の動作が確認できたら、セキュリティ向上のため古い IAM ユーザーの 「アクセスキー」を無効化（Deactivate） してください。
