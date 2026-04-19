# AWS Terraform Portfolio

このプロジェクトは、Terraformを使用してAWS上にポートフォリオインフラを構築するプロジェクトです。


## 🚀 技術ニュース「強制」要約デリバリー (Tech-Brief Delivery)
技術記事を自動収集し、生成AI（Claude 3 Haiku）で「3行」に構造化要約して通知する、エンジニアのための情報収集効率化ツールです。

### 1. サービス概要
「技術トレンドを追いたいが、読む時間がない」「自分に必要な記事か判断するのが苦痛」という課題を解決します。毎朝、厳選された要約が届くことで、記事の取捨選択が数秒で完了します。

🕒 圧倒的な時短効果 (Comparison)
指定URL（例：QiitaのAIタグ等）をソースとした場合の比較：

| 項目 | 手動で行う場合 | **本サービス（自動化）** |
| :--- | :--- | :--- |
| **巡回** | サイトを開き、新着か一読済みかを確認 | **EventBridgeが自動起動** |
| **内容確認** | 全文を読み込み、要約を考える | **Bedrock (AI) が3行で構造化要約** |
| **通知** | Slackへコピペして送信 | **SNS経由でSlackへ自動配信** |
| **コスト** | 数分〜数十分の人的リソース | **わずか数秒で完結** |

### 2. 開発の背景・目的
課題: 情報過多による「積読」の増加と、受動的な情報収集の難しさ。

解決策: AIによる構造化要約（メリット・既存差分・対象者）の自動配信。

技術目標: AWS無料枠をフル活用した**「ランニングコストほぼ0円」**のサーバーレス運用。

### 3. システム構成 (Architecture)
AWSの無料枠を最大限に活かし、12ヶ月経過後も低コストで維持できる構成を採用しています。

| サービス | 役割 | 無料枠・コスト工夫 |
| :--- | :--- | :--- |
| **EventBridge** | 定期実行スケジューラー | 100万イベント/月まで無料 |
| **AWS Lambda** | 記事取得・要約ロジック | 100万リクエスト/月まで無料 |
| **Amazon Bedrock** | AI記事要約 | Claude 3 Haiku使用で極小課金 |
| **DynamoDB** | 送信済み記事の管理 | 25GBまで永久無料 |
| **Amazon SNS** | Slack/Email通知 | 10万通知/月まで無料 |

### 🛠 使用技術
- **Language:** Python 3.12
- **IaC:** Terraform (HCL)
- **CI/CD:** GitHub Actions
- **AI Model:** Anthropic Claude 3 Haiku (via Amazon Bedrock)

### 4. チーム開発フロー (2名体制)
実務に近い開発プロセスを導入しています。

GitHub管理: Issueによるタスク管理と、プルリクエストベースのコードレビュー。

IaC (Terraform): S3 BackendによるState共有と、安全な同時実行。

標準化: リソース命名規則 [プロジェクト名]-[環境]-[役割] の徹底。

## 📏 命名規則とガードレール (Naming & Guardrails)
本プロジェクトでは、ヒューマンエラーを排除するため、Terraformのコード (`locals.tf`) によって物理名を強制生成するガードレールを導入しています。

詳細なルールや実装方法は、[開発ガイドライン：命名規則](docs/20_development/CONTRIBUTING.md#naming-rules) を参照してください。

### 5. こだわりポイント (Portfolio Score)
💰 徹底したコスト意識: アイドルコスト0円を実現するサーバーレス構成。

🧠 実用的なAIプロンプト: 「何ができるか」「既存との違い」「誰向けか」を抽出する特化型プロンプト。

🏗 インフラの堅牢性: Terraformの Outputs を活用し、インフラ設定値をアプリケーションへ安全に受け渡し。


## 開発環境の始め方
1. docs内のセットアップ手順を参考に、自分のPCに環境を構築する。


## ディレクトリ構成 (Directory Structure)

本プロジェクトのリポジトリ構成は以下の通りです。
実務的な運用を想定し、環境（dev/prod）の分離と、IaC（Terraform）のモジュール化を徹底しています。

```
.
├── .devcontainer/           # 開発環境定義 (Dev Containers)
│   ├── devcontainer.json    # VS Code設定（拡張機能、Linter自動実行など）
│   └── Dockerfile           # 開発用コンテナイメージ（Terraform, Python, AWS CLI同梱）
├── .vscode/                 # VS Code プロジェクト設定
│   └── settings.json        # 保存時の自動整形(terraform fmt)・構文チェック設定（HashiCorp拡張連携）
├── .github/                 # CI/CD設定
│   └── workflows/
│       └── terraform.yml    # GitHub ActionsによるインフラCI/CD（Linter・セキュリティ走査含む）
├── docs/                    # ドキュメント・設計図
│   ├── 00_setup/            # ローカルPC側のセットアップ手順
│   ├── 10_bootstrap/        # プロジェクト初期基盤の構築手順
│   ├── 20_development/      # 日々の開発・運用フロー（開発サイクルとデプロイ手順）
│   └── architecture.drawio  # システム構成図（Draw.io形式）
│   └── architecture2.drawio
│   └── architecture2.png
├── images/                  # README等で使用する画像
│   └── architecture.png     # システム構成図（画像形式）
├── infra/                   # インフラ定義 (Terraform)
│   ├── bootstrap/           # 初期セットアップ用（S3/DynamoDB作成）
│   │   ├── main.tf          # State保存用S3・ロック用DynamoDB（暗号化・リカバリ設定済）
│   │   ├── variables.tf     # 変数定義
│   │   └── .terraform.lock.hcl # プロバイダーのバージョン固定
│   ├── envs/                # 環境別設定
│   │   ├── dev/             # 開発環境 (Development)
│   │   │   ├── backend.tf   # tfstateのS3バックエンド設定（重複排除・SSOプロファイル対応済）
│   │   │   ├── main.tf      # 各モジュールの呼び出し（SNS→Lambdaの依存関係・連携を集約）
│   │   │   ├── locals.tf    # ガードレール：環境名とプロジェクト名からリソース物理名を自動生成
│   │   │   ├── outputs.tf   # 構築後のリソース名・ARNを自動表示（Python連携用）
│   │   │   ├── variables.tf # Sensitive設定・AIモデルID等を含む変数定義
│   │   │   └── .terraform.lock.hcl # プロバイダーのバージョン固定 (v5.x系準拠)
│   │   └── prod/            # 本番環境 (Production) ※devと共通ロジックで運用
│   └── modules/             # 再利用可能なコンポーネント
│       ├── dynamodb/        # DynamoDBリソース定義
│       │   ├── main.tf      # テーブル・TTL設定・Pay-per-request設定
│       │   ├── variables.tf # テーブル名の入力を定義
│       │   └── outputs.tf   # テーブル名・ARNを出力（Lambdaからの参照用）
│       ├── lambda/          # Lambda関数・IAMロール定義
│       │   ├── main.tf      # ソースZip化・SNS送信権限(IAM)・環境変数設定を集約
│       │   ├── variables.tf # SNSトピックARN・DynamoDB名等の受取口を定義
│       │   └── outputs.tf   # 関数名・ARNを出力
│       └── sns/             # SNSトピック定義
│           ├── main.tf      # トピック作成・アクセス制御ポリシー
│           ├── variables.tf # トピック名の入力を定義
│           └── outputs.tf   # 重要：Lambdaがメッセージを送るための「topic_arn」を出力
├── scripts/                 # 自動化スクリプト
│   ├── setup-windows.ps1    # Windows側環境構築（OSレイヤー）
│   └── setup-wsl.sh         # WSL2(Ubuntu)側環境構築
├── src/                     # アプリケーションコード (Python)
│   ├── lambda_function.py   # 技術記事取得・要約・通知ロジック本体
│   └── requirements.txt     # Python依存ライブラリリスト
├── .gitattributes           # 改行コードの自動正規化設定
├── .gitignore               # 除外設定（tfvars、plan、pycache、.terraform等）
├── .python-version          # プロジェクト標準のPythonバージョン(3.12)を指定
├── pyproject.toml           # Python静的解析設定 (Ruff)：フォーマット・Linterルール定義
└── README.md                # 本ドキュメント（セットアップ手順・分担ルールを記載）
```


## 開発環境の設計思想
- **再現性**: Dev Containersを採用し、どのマシンでも同一のTerraform/AWS CLIバージョンで動作することを保証。
- **自動化**: Windows/WSLそれぞれのセットアップスクリプトにより、環境構築の工数を最小化。


<h2 id="system-architecture">システム構成図</h2>

<p align="center">
  <img src="./images/architecture.png" alt="システム構成図" width="800">
</p>

<p align="center">
  <img src="./images/architecture2.png" alt="システム構成図" width="800">
</p>

```mermaid
graph TD
    subgraph Windows_Host ["Windows 11 (Host OS)"]
        A[Docker Desktop]
        B[VS Code]
        C[PowerShell / winget]
    end

    subgraph WSL2_Ubuntu ["WSL2 (Ubuntu 24.04)"]
        D[scripts/setup-wsl.sh]
        E[~/portfolio]
        F[.bashrc / wsl.conf]
    end

    subgraph Dev_Container ["Dev Container (Docker)"]
        G[Terraform v1.14.8]
        H[AWS CLI / tflint / tfsec]
        I[VS Code Extensions]
    end

    C -->|Install| A
    C -->|Install| B
    B -->|Remote Connect| WSL2_Ubuntu
    A -->|Backend| WSL2_Ubuntu
    WSL2_Ubuntu -->|Build & Mount| Dev_Container
```

```mermaid
sequenceDiagram
    autonumber
    participant Win as Windows (Admin)
    participant WSL as WSL2 (Ubuntu)
    participant Docker as Docker Desktop
    participant Dev as Dev Container

    Win->>Win: setup-windows.ps1 (winget install)
    Win->>WSL: wsl --install
    WSL->>WSL: setup-wsl.sh (Permission/DNS/Links)
    WSL->>Win: wsl --shutdown (Reset)
    Win->>Docker: Start & WSL Integration
    WSL->>WSL: code .
    WSL->>Dev: Reopen in Container
    Dev->>Dev: Dockerfile Build (Terraform/AWS CLI)
    Note over Dev: Ready to Develop!
```
