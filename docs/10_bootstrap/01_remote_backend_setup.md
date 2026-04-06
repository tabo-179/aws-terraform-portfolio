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
terraform init
terraform apply
```

### 4. 開発環境（Dev）の初期化
`infra/envs/dev/backend.tf` を作成し、S3 バケット名等のバックエンド設定を記述します。
その後、バックエンドを有効化します。

```
cd ../envs/dev
terraform init
```

---

### 💡 最後にやっておくべきこと

今、`infra/envs/dev` ディレクトリに **`.terraform`** というフォルダや **`.terraform.lock.hcl`** というファイルができているはずです。

* **`.terraform/`**: これはプラグインなどの一時ファイルなので、**Gitには絶対に入れません**（通常 `.gitignore` で除外されています）。
* **`.terraform.lock.hcl`**: これは逆に、**Gitに入れて共有すべき**ファイルです。