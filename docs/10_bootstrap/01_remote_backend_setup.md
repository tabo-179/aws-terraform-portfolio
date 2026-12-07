# 01. Remote Backend のセットアップ手順

[Setup: Docker (完了)](../00_setup/03_setup-docker.md) -> [**Step 01: Remote Backend (今ここ)**] -> [Step 02: IAM Identity Center](02_iam_identity_center_setup.md)

Terraform の State 管理用 S3/DynamoDB を作成し、開発環境（dev）からその Backend を参照できるようにします。

State とは「今 AWS 上に何があるか」を Terraform が記録したファイルです。これを手元ではなく S3 に置き、DynamoDB で同時実行をロックすることで、チームでも同じ構成を安全に扱えます。

※ `aws sso login --profile sso-admin` がまだ使えない場合は、先に [02_iam_identity_center_setup.md](02_iam_identity_center_setup.md) を実施してください。

- 手順
    - 1. 開発環境の起動
    - 2. AWS 認証
    - 3. 初期基盤（Bootstrap）の構築 ※作成済みならスキップ可
    - 4. 設定ファイル（.tfvars）の準備 ※作成済みならスキップ可
    - 5. 開発環境（Dev）の初期化

## 1. 開発環境の起動
- VS Code で `Dev Containers: Reopen in Container` を実行。

ここがポイント！
Docker セットアップ後と同じ操作です。右下に 「Reopen in Container」 と出たらクリックしてください。通知が出ない場合は、左下の青いマーク `><` をクリックし、`Dev Containers: Reopen in Container` を選んでください。

以降の `terraform` コマンドは、コンテナ内のターミナル（Ctrl + @）で実行します。

## 2. AWS 認証
Terraform が AWS を操作できるよう、SSO でログインします。トークンの有効期限が切れていると `terraform apply` が失敗するため、作業前に毎回実行する想定です。

- ホスト側（WSL/OS）のターミナルでログインを実行：
```bash
aws sso login --profile sso-admin
```

ブラウザが開くので、承認ボタンを押してください。成功すると `Successfully logged into Start URL: ...` のように表示されます。

判定: `aws sts get-caller-identity --profile sso-admin` がエラーなく Account / UserId を返せばOKです。

## 3. 初期基盤（Bootstrap）の構築
Terraform の State 管理用 S3/DynamoDB を作成します。

バケット名・テーブル名は `infra/bootstrap/locals.tf` で `{project_name}-{environment}-tfstate` / `{project_name}-{environment}-tfstate-lock` として自動生成されます（例: `tech-brief-dev-tfstate`）。

### 作成済みの場合（スキップ可）
すでに State 管理用の S3 バケットと DynamoDB テーブルがある場合、この手順の `terraform apply` は不要です。次の「4. 設定ファイル（.tfvars）の準備」へ進んでください。

確認例:
```bash
aws s3 ls --profile sso-admin
aws dynamodb list-tables --profile sso-admin --region ap-northeast-1
```
一覧に `tech-brief-dev-tfstate` と `tech-brief-dev-tfstate-lock`（または自分の `project_name` で作った同名のリソース）があれば作成済みです。

### 初めて作成する場合
```bash
cd infra/bootstrap
# 手順追加: サンプルから設定ファイルを作成
cp terraform.tfvars.example terraform.tfvars
# (必要に応じて terraform.tfvars 内のバケット名を編集)
```

`terraform.tfvars` は Git 管理外です。`project_name` を変えると S3/DynamoDB の名前も変わるので、後述の `backend.tf` と揃えてください。

```bash
terraform init
terraform apply
```

- `terraform init` … 作業ディレクトリの初期化です。AWS Provider などのプラグインを取得し、`.terraform/` を作ります。初めてそのフォルダで Terraform を使うときに必要です。
- `terraform apply` … 実際に AWS へ S3 / DynamoDB を作成します。実行すると変更内容（Plan）が出るので確認し、`Enter a value:` で `yes` と入力します。

成功すると、State 用バケットとロック用テーブルが AWS 上に作られます。この Bootstrap 用 Terraform 自体の State は、最初だけローカル（`infra/bootstrap` 配下）に残ります。

## 4. 設定ファイル（.tfvars）の準備
各環境を動かすための設定ファイルを作成します。
terraform.tfvars は Git 管理外のため、手動で作成が必要です。

### 作成済みの場合（スキップ可）
`infra/envs/dev/terraform.tfvars`（本番を使うなら `infra/envs/prod/terraform.tfvars` も）が既にある場合は、コピー作業は不要です。中身が自分の環境に合っているかだけ確認してください。

```bash
# 開発環境 (dev)
cd ../envs/dev
cp terraform.tfvars.example terraform.tfvars

# 本番環境 (prod) ※必要に応じて
cd ../prod
cp terraform.tfvars.example terraform.tfvars
```

Slack Webhook や通知メールなど、環境固有の値は `terraform.tfvars` 側に書きます。example のまま apply すると、自分の通知先ではない値で作ってしまうので注意してください。

## 5. 開発環境（Dev）の初期化
infra/envs/dev/backend.tf を開き、bucket 名と dynamodb_table 名が手順3で作成したものと一致しているか確認・修正してください。
その後、初期化を行います。

ここがポイント！
`backend.tf` は「dev 環境の State を、手順3の S3/DynamoDB に保存する」ための接続先指定です。名前が違うと `terraform init` が失敗します。

現状の例:
```hcl
bucket         = "tech-brief-dev-tfstate"
dynamodb_table = "tech-brief-dev-tfstate-lock"
```

```bash
cd ../envs/dev
terraform init
```

成功すると `Terraform has been successfully initialized!` と表示されます。ここで初めて、dev 環境の State が Remote Backend（S3）を使う状態になります。

※ 手順3をスキップした場合でも、この `terraform init` は各端末・各コンテナで必要です（プラグイン取得と Backend 接続のため）。

---

### 💡 最後にやっておくべきこと

今、`infra/envs/dev` ディレクトリに **`.terraform`** というフォルダや **`.terraform.lock.hcl`** というファイルができているはずです。

* **`.terraform/`**: これはプラグインなどの一時ファイルなので、**Gitには絶対に入れません**（通常 `.gitignore` で除外されています）。
* **`.terraform.lock.hcl`**: これは逆に、**Gitに入れて共有すべき**ファイルです。

---
👉 [前のステップ：03_setup-docker.md へ戻る](../00_setup/03_setup-docker.md)

👉 [次のステップ：02_iam_identity_center_setup.md へ進む](02_iam_identity_center_setup.md)
