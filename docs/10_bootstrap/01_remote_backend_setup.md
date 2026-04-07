## セットアップ手順

### 1. 開発環境の起動
- VS Code で `Dev Containers: Reopen in Container` を実行。

### 2. AWS 認証
- ホスト側（WSL/OS）のターミナルでログインを実行：
```
  aws sso login --profile sso-admin
```
### 3. 初期基盤（Bootstrap）の構築
Terraform の State 管理用 S3/DynamoDB を作成します。

```
cd infra/bootstrap
# 手順追加: サンプルから設定ファイルを作成
cp terraform.tfvars.example terraform.tfvars 
# (必要に応じて terraform.tfvars 内のバケット名を編集)

terraform init
terraform apply
```

### 4. 設定ファイル（.tfvars）の準備
各環境を動かすための設定ファイルを作成します。
terraform.tfvars は Git 管理外のため、手動で作成が必要です。
```
# 開発環境 (dev)
cd ../envs/dev
cp terraform.tfvars.example terraform.tfvars

# 本番環境 (prod) ※必要に応じて
cd ../prod
cp terraform.tfvars.example terraform.tfvars
```

### 5. 開発環境（Dev）の初期化
infra/envs/dev/backend.tf を開き、bucket 名と dynamodb_table 名が手順3で作成したものと一致しているか確認・修正してください。
その後、初期化を行います。
```
cd ../envs/dev
terraform init
```

---

### 💡 最後にやっておくべきこと

今、`infra/envs/dev` ディレクトリに **`.terraform`** というフォルダや **`.terraform.lock.hcl`** というファイルができているはずです。

* **`.terraform/`**: これはプラグインなどの一時ファイルなので、**Gitには絶対に入れません**（通常 `.gitignore` で除外されています）。
* **`.terraform.lock.hcl`**: これは逆に、**Gitに入れて共有すべき**ファイルです。