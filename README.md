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
- **Language:** Python 3.15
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
2. ローカル実行、テスト、Lint、Terraformの確認・適用は[日常の開発・運用手順](docs/30_operations/OPERATIONS.md)を参照する。


## ディレクトリ構成 (Directory Structure)

本プロジェクトのリポジトリ構成は以下の通りです。
実務的な運用を想定し、環境（dev/prod）の分離と、IaC（Terraform）のモジュール化を徹底しています。

```
.
├── .devcontainer/           # 開発環境定義 (Dev Containers)
│   ├── devcontainer.json    # VS Code設定（拡張機能、Linter自動実行など）
│   └── Dockerfile           # 開発用コンテナイメージ（Terraform, Python, AWS CLI同梱）
├── .vscode/                 # VS Code プロジェクト設定
│   └── settings.json        # 保存時の自動整形・構文チェック設定
├── .github/                 # CI/CD設定
│   └── workflows/
│       └── terraform.yml    # GitHub ActionsによるインフラCI/CD
├── docs/                    # ドキュメント・設計図
│   ├── 00_setup/            # ローカルPC側のセットアップ手順
│   ├── 10_bootstrap/        # プロジェクト初期基盤の構築手順
│   ├── 20_development/      # 日々の開発・運用フロー
│   ├── 30_operations/       # ローカル実行・テスト・Terraform運用手順
│   ├── architecture.drawio  # システム構成図
│   └── architecture2.drawio
├── images/                  # README等で使用する画像
│   ├── architecture.png     # システム構成図（画像形式）
│   └── architecture2.png
├── infra/                   # インフラ定義 (Terraform)
│   ├── bootstrap/           # 初期セットアップ用（S3/DynamoDB作成）
│   │   ├── main.tf          # State保存用S3・ロック用DynamoDB（暗号化済）
│   │   └── variables.tf
│   ├── envs/                # 環境別設定
│   │   ├── dev/             # 開発環境 (Development)
│   │   │   ├── backend.tf   # tfstateのS3バックエンド設定
│   │   │   ├── main.tf      # モジュール呼び出し（EventBridge→Lambda→SNSの連鎖を集約）
│   │   │   ├── locals.tf    # ガードレール：命名規則「tech-brief-dev-[役割]」の自動生成
│   │   │   ├── outputs.tf   # 構築後のリソース名・ARNを表示（Python連携・確認用）
│   │   │   └── variables.tf # AIモデルID等を含む変数定義
│   │   └── prod/            # 本番環境 (Production) ※devと共通ロジック
│   └── modules/             # 再利用可能なコンポーネント
│       ├── dynamodb/        # DynamoDBリソース定義
│       │   ├── main.tf      # テーブル・TTL(expires_at)設定・Pay-per-request設定
│       │   ├── variables.tf
│       │   └── outputs.tf
│       ├── lambda/          # Lambda関数・IAMロール定義
│       │   ├── main.tf      # ソースZip化・CloudWatch Logs（7日間保持）設定
│       │   ├── iam.tf       # 権限集約：Bedrock/SNS/DynamoDBへの最小権限を定義
│       │   ├── variables.tf # 各リソースARN等の受取口
│       │   └── outputs.tf
│       ├── sns/             # SNSトピック定義
│       │   ├── main.tf      # トピック作成・Publish制限ポリシー
│       │   ├── variables.tf
│       │   └── outputs.tf
│       └── eventbridge/     # スケジューラ定義
│           ├── main.tf      # 定期実行ルール・Lambda起動許可(Permission)設定
│           ├── variables.tf
│           └── outputs.tf
├── scripts/                 # 自動化スクリプト
│   ├── setup-windows.ps1    # Windows側環境構築
│   └── setup-wsl.sh         # WSL2側環境構築
├── src/                     # アプリケーションコード (Python v3.15)
│   ├── lambda_function.py   # 技術記事取得・Bedrockによる要約ロジック本体
│   └── requirements.txt     # 依存ライブラリ (Boto3等)
├── .python-version          # プロジェクト標準のPythonバージョン
├── pyproject.toml           # Python静的解析設定 (Ruff)：Linter/Formatter定義
└── README.md                # 本ドキュメント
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

## ブランチ運用について
- issueを使って管理する。

### 1. タスク作成（Issue）
まずは「何をやるか」を Issue（イシュー）に立てる。

- **タイトルの書き方:** `[種類] 内容`
- 「種類」は3つ
  - **[機能]** ：新しく何かを作るとき
    - 例）`[機能] トップページにボタンを作る`
  - **[バグ]** ：壊れているのを直すとき
    - 例）`[バグ] スマホで見ると文字が小さすぎるのを直す`
  - **[相談]** ：やり方をみんなに聞きたいとき
    - 例）`[相談] 背景色は青と白どっちがいい？`
- Issueを作ると勝手に番号（例：#5）がつくので、その番号をブランチ名に入れる

### 2. ブランチの作り方
作業は必ず「専用の枝（ブランチ）」で行う。

- **ブランチ名のルール:** `issue-{番号}`
- **例:** 作成した「issue 5」に対して `issue-5`

### 3. コミットメッセージ（保存時のメモ）
「何をしたか」を日本語で書き、先頭に #issue番号 を入れる。
- **ルール:** `#番号 やったことの内容`
- **例文:**
    - `#5 ボタンを追加した`
    - `#12 スマホ用のフォントサイズを調整`
- **理由:** これで作業履歴がIssue側に自動でリンクされる。

### 4. 合流のやり方（Pull Request / PR）
作業が終わったら、メインのコードに合流（マージ）させる。
- **やり方:** GitHubで "New pull request" を作成。
- **説明欄に書くこと:** 1行目に `closes #番号` と書く。
    - ※`closes #番号` と書くことで、マージされると同時にIssueも自動で「完了（Closed）」になるらしい。
    - 例）`Closes #5`, `closes #5`（大文字、小文字は問わない）
- **PR依頼:** 「PR出したから見てほしい」をSlack上で依頼

### 困ったときは？
- 「なんか困った！」「変なことしちゃった！」と思ったらすぐに相談。
- **mainブランチが無事なら何とかなるので大丈夫**

## バグ、トラブル対応の記載先について
- 対応内容はIssuesを使って管理する。
    - 対応済みであってもナレッジを残すため、**後付で対応内容を記載すること**。

### Issuesの作り方
- Issue作成時はテンプレートの`「バグ」の報告`を選択する。
    - `bug`Labelsでトラブルを一覧で追えるようにするため。
- 元issueがある場合は`Relationships`に登録して関連付ける。