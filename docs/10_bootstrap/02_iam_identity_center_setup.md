# 02. IAM Identity Center 構築・移行手順

[Setup: Docker (完了)](../00_setup/03_setup-docker.md) -> [Step 01: Remote Backend (完了)](01_remote_backend_setup.md) -> [**Step 02: IAM Identity Center (今ここ)**]

本プロジェクトでは、セキュアなマルチアカウント管理とログイン体験向上のため、従来の IAM ユーザー（アクセスキー）を廃止し、**IAM Identity Center (旧 AWS SSO)** による認証を採用します。

ここでの目的は、ブラウザと CLI（`aws` / Terraform）の両方を `sso-admin` プロファイルで同じ仕組みからログインできるようにすることです。[01_remote_backend_setup.md](01_remote_backend_setup.md) の `aws sso login --profile sso-admin` は、この手順が終わっていることが前提です。

- 手順
    - 1. Identity Center の有効化 ※有効化済みならスキップ可
    - 2. ユーザーとグループの作成 ※作成済みならスキップ可
    - 3. 権限セット (Permission Sets) の作成 ※作成済みならスキップ可
    - 4. AWS アカウントへの割り当て ※割り当て済みならスキップ可
    - 5. ローカル PC のセットアップ (CLI 設定) ※`sso-admin` 済みならスキップ可
    - 6. Terraform での記述例
    - 7. 既存 IAM ユーザーの無効化（重要） ※古いアクセスキーが無ければスキップ可

## 1. Identity Center の有効化
AWS 側で「SSO でログインできる入り口」を作ります。有効化はアカウントあたり一度だけで、ポータル URL は後の CLI 設定で使います。

### 有効化済みの場合（スキップ可）
コンソールの IAM Identity Center ダッシュボードが既に開き、**「AWS アクセスポータルの URL」** が表示されていれば有効化済みです。URL をブックマークしていなければ、ここでコピーしてください。

1. AWS コンソールで「IAM Identity Center」を検索。
2. **「有効にする」** ボタンをクリック（リージョン：`ap-northeast-1` 東京を選択）。
3. ダッシュボードにある **「AWS アクセスポータルの URL」** をコピーし、ブラウザのブックマークに登録してください。

## 2. ユーザーとグループの作成
人を直接アカウントに紐づけず、グループ経由で権限を付けるための準備です。後から共同開発者を足すときも、グループへ追加するだけで済みます。

### 作成済みの場合（スキップ可）
`developers` グループがあり、自分（と共同開発者）がそのグループに入っていればスキップできます。招待メールが未処理なら、先にパスワード設定だけ済ませてください。

1. **グループ**: `developers` グループを作成。
2. **ユーザー**: 自分と共同開発者の2名分を作成（メールアドレスを使用）。
3. **招待**: 届いた招待メールから、各自ログインパスワードを設定。
4. **追加**: 作成したユーザーを `developers` グループに追加。

## 3. 権限セット (Permission Sets) の作成
権限セットは「そのグループが AWS 上で何をしてよいか」のテンプレートです。本プロジェクトの Bootstrap / Terraform 実行では管理者相当の権限が必要なため、定義済みの `AdministratorAccess` を使います。

### 作成済みの場合（スキップ可）
権限セット一覧に **`AdminAccess`** があれば作成済みです。

1. 「権限セット」→「権限セットを作成」をクリック。
2. 「定義済みの権限セット」を選択し、リストから **`AdministratorAccess`** を選択。
3. 名前を **`AdminAccess`** として保存。

## 4. AWS アカウントへの割り当て
「どのアカウントに」「どのグループを」「どの権限セットで」入れるかを結びます。これが無いと、ポータルにログインできてもアカウントを操作できません。

### 割り当て済みの場合（スキップ可）
対象 AWS アカウントに `developers` グループと `AdminAccess` が割り当て済みならスキップできます。

1. 「AWS アカウント」メニューから、対象の AWS アカウントを選択。
2. 「ユーザーまたはグループを割り当て」をクリック。
3. `developers` グループを選択し、次の画面で `AdminAccess` 権限セットを選択して完了。

## 5. ローカル PC のセットアップ (CLI 設定)
ターミナル（VS Code または WSL/OS 側）で以下を実行します。

この手順は「手元の `~/.aws/config` に SSO 用プロファイルを書く」作業です。一度設定すれば、以降は `aws sso login --profile sso-admin` だけで再ログインできます。

### 設定済みの場合（スキップ可）
`~/.aws/config` に `sso-admin` プロファイルがあり、`aws sso login --profile sso-admin` が通る場合はスキップできます。

```bash
aws configure sso
```

対話形式の入力内容:

| 質問 | 入れるもの |
| :--- | :--- |
| SSO session name | 任意の名前。例えば `my-session`（ローカルの `~/.aws/config` で使う名前） |
| SSO start URL | 手順1でメモしたポータルURL |
| SSO region | `ap-northeast-1`（IAM Identity Center のプライマリリージョン） |
| SSO registration scopes | 基本はそのまま Enter |
| （ブラウザが開くので承認ボタンを押す） | ポータルで許可する |
| Default client Region | `ap-northeast-1` |
| Default output format | `json`（そのまま Enter でもOK） |
| CLI profile name | `sso-admin` ★ここを統一するのが重要です |

判定: ログイン後に以下がエラーなく動けばOKです。
```bash
aws sts get-caller-identity --profile sso-admin
```

※ コンテナ側の `AWS_PROFILE` も `sso-admin` になっています。別名で作ると毎回 `--profile` 指定が必要になるため、名前は揃えてください。

## 6. Terraform での記述例
プロジェクト内の provider.tf 等では、以下のプロファイル名を使用します。

ここを変える場合は、`backend.tf` や Dev Container の `AWS_PROFILE` も同じ名前に揃える必要があります。通常はそのまま使います。

```hcl
provider "aws" {
  region  = "ap-northeast-1"
  profile = "sso-admin"
}
```

## 7. 既存 IAM ユーザーの無効化（重要）
Identity Center でのログインと Terraform の動作が確認できたら、セキュリティ向上のため古い IAM ユーザーの 「アクセスキー」を無効化（Deactivate） してください。

### 対象が無い場合（スキップ可）
IAM ユーザーのアクセスキーを使っていない（最初から SSO のみ）場合は、この手順は不要です。

無効化の前に、[01_remote_backend_setup.md](01_remote_backend_setup.md) の `terraform init` や `aws sso login --profile sso-admin` が通ることを確認してください。古いキーを先に消すと、SSO 設定が終わるまで AWS 操作ができなくなります。

---
👉 [前のステップ：01_remote_backend_setup.md へ戻る](01_remote_backend_setup.md)

👉 [セットアップ手順（Docker）へ戻る](../00_setup/03_setup-docker.md)
