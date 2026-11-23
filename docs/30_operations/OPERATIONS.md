# 日常の開発・運用手順

- このページでは、ローカル実行、テスト、コードチェック、Terraformの適用手順をまとめます。
- コマンド例はプロジェクトルートが `/workspaces/portfolio` の Linux、WSL、Dev Container 環境を想定しています。作業環境に合わせてパスを読み替えてください。

## Pythonアプリケーションのローカル実行

- ローカル実行には、プロジェクトルートの `local_config/config.yaml` と `local_config/.env` が必要です。

- `.env` には秘密情報を含めるため、.gitignoreで追跡対象から除外しています。

プロジェクトルートから実行する場合:

```bash
cd /workspaces/portfolio
LAMBDA_ENVIRONMENT=local python src/main.py
```

`src` ディレクトリから実行する場合:

```bash
cd /workspaces/portfolio/src
LAMBDA_ENVIRONMENT=local python main.py
```

`LAMBDA_ENVIRONMENT=local` はコマンドライン引数ではなく、実行時に設定する環境変数です。

|コマンドの各部分|意味|
|:----|:----|
|python|Pythonを起動する|
|-m pytest|Python経由で pytest モジュールを実行する|
|tests/test_config.py|実行対象のテストファイル|
|::test_get_ssm_parameter_returns_value|そのファイル内の、このテスト関数だけを実行する|
|-v|テスト名や結果を詳しく表示する（verbose）|

例）
`python -m pytest tests/test_config.py -k "load_aws_config" -v`

|部分|意味|
|:----|:----|
|python|Pythonインタープリターを起動する|
|-m|指定したPythonモジュールを実行するためのオプション|
|pytest|Pythonのテスト実行ツール|
|tests/test_config.py|テスト対象のファイル|
|-k|テスト名で実行対象を絞り込むオプション|
|load_aws_config|テスト名に含まれる文字列の検索条件|
|-v|テスト名や実行結果を詳しく表示するオプション|

例）
`pytest -v tests/test_config.py -k "load_aws_config"`

|部分|意味|
|:----|:----|
|pytest|Pythonのテスト実行ツールを起動するコマンド|
|-v|テスト名や実行結果を詳しく表示するオプション|
|tests/test_config.py|テスト対象のファイル|
|-k|テスト名で実行対象を絞り込むオプション|
|load_aws_config|テスト名に含まれる文字列の検索条件|

## Pythonテスト

- コマンドはプロジェクトルートから実行します。

テストファイル内の特定のテスト関数だけを実行する場合:

```bash
python -m pytest tests/test_config.py::test_get_ssm_parameter_returns_parameter_value -v
```

テスト名に文字列を含むテストだけを実行する場合:

```bash
python -m pytest tests/test_config.py -k "load_config_from_aws" -v
```

テストファイルを指定して実行する場合:

```bash
python -m pytest tests/test_config.py -v
```

すべてのテストを実行する場合:

```bash
python -m pytest -v
```

- `python -m pytest` は、コマンドで使用しているPython環境からpytestを起動します。仮想環境を使う場合は、先にその仮想環境を有効化してください。

## Pythonコードのチェック

- プロジェクトルートから実行します。

```bash
# 自動修正できる指摘を修正
ruff check --fix src

# フォーマットを適用
ruff format src

# 残っている指摘を確認
ruff check src
```

## Terraformのフォーマット

- プロジェクトルートから実行します。

```bash
# フォーマット違反を確認
terraform fmt -check -recursive

# フォーマットを適用
terraform fmt -recursive

# 再確認
terraform fmt -check -recursive
```

チェック時にファイル名が表示された場合は、そのファイルにフォーマット違反があります。修正後のチェックで何も表示されず、終了コードが成功を示せば完了です。

## Terraformの検証・AWS適用

以下は開発環境（`dev`）の例です。AWS SSOのプロファイルを使用できる状態にしてから実行してください。`apply` の前には必ずプランの変更内容を確認します。

```bash
aws sso login
cd /workspaces/portfolio/infra/envs/dev

# 初回、またはプロバイダー・モジュール構成の変更後に実行
terraform init

# Terraform設定の検証
terraform validate

# 適用内容を確認
terraform plan

# 確認した内容をAWSに適用
terraform apply
```

`terraform apply` で確認を求められた場合は、表示された変更内容を確認してから承認してください。本番環境へ適用する場合は `infra/envs/prod` で同じ手順を実行し、対象環境とプランを特に慎重に確認してください。


