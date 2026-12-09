# AWS Terraform Portfolio

このプロジェクトは、Terraformを使用してAWS上にポートフォリオインフラを構築するプロジェクトです。

## 技術ニュース自動収集・AI要約通知システム

技術記事を自動収集し、生成AIで構造化要約して通知する情報収集効率化ツールです。

### 1. サービス概要

「技術トレンドを追いたいが、読む時間がない」「自分に必要な記事か判断するのが大変」という課題を解決します。

定期的に技術記事を収集し、AIによる要約を配信することで、記事の取捨選択にかかる時間を削減します。

#### 自動化による効率化

| 項目 | 手動で行う場合 | 本サービス |
| :--- | :--- | :--- |
| 記事収集 | サイトを開いて新着記事を確認 | EventBridgeによる定期実行 |
| 内容確認 | 記事を読み込み、自分で要約 | 生成AIによる要約 |
| 通知 | 内容を手動で転記・送信 | Slackへの自動投稿 |

#### デモ動画

https://github.com/user-attachments/assets/64f06c35-d228-49c4-8317-3b636ce5d1a0



### 2. 開発の背景・目的

**課題**

- 情報過多による記事の積読
- 技術トレンドを継続的に追いかける負担
- 自分に必要な情報を選別する難しさ

**解決策**

- 技術記事の自動収集
- 生成AIによる構造化要約
- 要約結果の自動通知

**技術目標**

AWSのサーバーレスサービスを活用し、運用コストを抑えたシステムを構築することを目指します。

### 3. システム構成

AWSのマネージドサービスを活用し、サーバーの常時稼働が不要な構成を採用しています。

| サービス | 役割 |
| :--- | :--- |
| Amazon EventBridge | 定期実行スケジューラー |
| AWS Lambda | 記事取得・AI要約処理、Slack投稿 |
| Amazon Bedrock | 生成AIによる記事要約 |
| Amazon DynamoDB | 送信済み記事の管理 |
| Amazon SNS | エラー発生時の通知 |

**生成AIについて**

生成AIにはAmazon Bedrockを使用しています。

- 現在のモデル：`apac.amazon.nova-micro-v1:0`（APAC Nova Micro）
- モデルIDは設定によって切り替えられる構成を想定しています。

### 使用技術

| 分類 | 技術 |
| :--- | :--- |
| Language | Python |
| IaC | Terraform (HCL) |
| Cloud | AWS |
| AI | Amazon Bedrock |
| CI/CD | GitHub Actions |
| Development Environment | Dev Containers |

### 4. チーム開発フロー

2名体制での開発を想定し、実務に近い開発プロセスを取り入れています。

**GitHub管理**

- Issueによるタスク管理
- Pull Requestベースのコードレビュー

**IaC（Terraform）**

- S3 BackendによるTerraform Stateの共有
- チームでのインフラ管理

**命名規則**

リソース命名規則として、以下の形式を採用しています。

`[プロジェクト名]-[環境]-[役割]`

## 命名規則とガードレール

本プロジェクトでは、Terraformのコード（`locals.tf`）を利用してリソース名を生成し、命名規則を統一しています。

詳細なルールや実装方法は、[開発ガイドライン：命名規則](docs/20_development/CONTRIBUTING.md#naming-rules) を参照してください。

### 5. 設計・実装上のこだわり

**コストを意識したインフラ設計**

AWSのサーバーレスサービスを活用し、リソースの常時稼働を避けることでランニングコストの削減を目指しています。

**生成AIの活用**

Amazon Bedrockを利用し、技術記事の内容を構造化して要約します。将来的なモデル変更にも対応できる構成を目指しています。

**インフラとアプリケーションの分離**

TerraformのOutputsを活用し、インフラの設定値をアプリケーション側へ受け渡す設計を採用しています。

## 開発環境の始め方

1. `docs/` 内のセットアップ手順を参考に、開発環境を構築します。
2. ローカル実行、テスト、Lint、Terraformの確認・適用については、[日常の開発・運用手順](docs/30_operations/OPERATIONS.md) を参照してください。

## ディレクトリ構成

本プロジェクトでは、環境（dev/prod）の分離とTerraformモジュール化を意識したリポジトリ構成を採用しています。

```text
.
├── .devcontainer/   # Dev Containers設定
├── .vscode/         # VS Code設定
├── .github/         # GitHub Actions等の設定
├── docs/            # ドキュメント・設計資料
├── images/          # README等で使用する画像
├── infra/           # Terraformによるインフラ定義
├── scripts/         # 開発環境構築用スクリプト
├── src/             # アプリケーションコード
│   └── requirements.txt
│   └── ...
├── test/            # テストコード
├── .python-version  # Pythonバージョン管理
├── pyproject.toml   # Python静的解析・フォーマット設定
└── README.md
```

## 開発環境の設計思想

**再現性**

Dev Containersを採用し、開発に必要なツールやバージョンを統一することで、環境による差異を抑制します。

**自動化**

WindowsおよびWSL環境向けのセットアップスクリプトを用意し、開発環境構築の作業を効率化します。

## システム構成図

### AWSシステム構成図

![システム構成図](./images/architecture3.png)

### 開発環境構成図

![開発環境構成図](./images/architecture2.png)

## 開発環境の構築フロー

```mermaid
graph TD
    subgraph Windows_Host ["Windows 11 (Host OS)"]
        A[Docker Desktop]
        B[VS Code]
        C[PowerShell / winget]
    end

    subgraph WSL2_Ubuntu ["WSL2 (Ubuntu)"]
        D[setup-wsl.sh]
        E[Project Directory]
    end

    subgraph Dev_Container ["Dev Container"]
        G[Terraform]
        H[AWS CLI / Linter]
        I[VS Code Extensions]
    end

    C --> A
    C --> B
    B --> WSL2_Ubuntu
    A --> WSL2_Ubuntu
    WSL2_Ubuntu --> Dev_Container
```

## 開発環境のセットアップフロー

```mermaid
sequenceDiagram
    autonumber
    participant Win as Windows
    participant WSL as WSL2
    participant Docker as Docker Desktop
    participant Dev as Dev Container

    Win->>Win: setup-windows.ps1
    Win->>WSL: WSL2のセットアップ
    WSL->>WSL: setup-wsl.sh
    WSL->>Docker: Docker連携
    WSL->>Dev: Dev Container起動
    Dev->>Dev: 開発ツールの準備
    Note over Dev: 開発開始
```

## ブランチ運用について

GitHub Issuesを利用してタスクを管理します。

### 1. タスク作成（Issue）

作業を開始する前に、Issueを作成します。

**タイトルの書き方**

`[種類] 内容`

種類は以下の3つを基本とします。テンプレートから選択してください。

- `[機能]`：新しい機能を追加するとき
- `[バグ]`：不具合を修正するとき
- `[相談]`：設計や実装方法について相談するとき

Issueを作成すると自動的に番号が割り当てられます。

### 2. ブランチの作成

作業は専用のブランチで行います。

**ブランチ名のルール**

`issue-{番号}`

例：Issue #5の場合

`issue-5`

### 3. コミットメッセージ

コミットメッセージには、Issue番号と作業内容を記載します。

**ルール**

`#番号 作業内容`

**例**

- `#5 ボタンを追加`
- `#12 スマートフォン用のフォントサイズを調整`

### 4. Pull Request

作業完了後、GitHubでPull Requestを作成します。

**Pull Requestの説明欄**

Issueと自動的に関連付けるため、以下を記載します。

`Closes #番号`

Pull Requestのレビューを依頼し、内容を確認したうえでmainブランチへマージします。

### 困ったときは

- 問題が発生した場合は、早めにチームメンバーへ相談します。
- mainブランチの状態を維持し、変更履歴を管理します。

## バグ・トラブル対応の記録

バグやトラブルへの対応はGitHub Issuesで管理します。

対応が完了した場合も、再発防止やナレッジ共有のため、対応内容を記録します。

### Issueの作成方法

- Issue作成時は「バグ」の報告テンプレートを使用します。
- `bug` ラベルを設定し、トラブルを分類します。
- 関連するIssueがある場合は、Relationshipsに登録して関連付けます。
