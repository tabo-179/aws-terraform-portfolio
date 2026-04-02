# AWS Terraform Portfolio

このプロジェクトは、Terraformを使用してAWS上にポートフォリオインフラを構築するプロジェクトです。

## 開発環境の始め方
1. docs内のセットアップ手順を参考に、自分のPCに環境を構築する。

## ディレクトリ構成 (Directory Structure)

本プロジェクトのリポジトリ構成は以下の通りです。
実務的な運用を想定し、環境（dev/prod）の分離と、IaC（Terraform）のモジュール化を徹底しています。

```text
.
├── .devcontainer/           # 開発環境定義 (Dev Containers)
│   ├── devcontainer.json    # VS Code設定（拡張機能、Linter自動実行など）
│   └── Dockerfile           # 開発用コンテナイメージ（Terraform, Python, AWS CLI同梱）
├── .github/                 # CI/CD設定
│   └── workflows/
│       └── terraform.yml    # GitHub ActionsによるインフラCI/CDパイプライン
├── docs/                    # ドキュメント・設計図
│   ├── architecture.drawio  # システム構成図（Draw.io形式）
│   └── setup-guide.md       # 詳細なセットアップ手順書
├── images/                  # README等で使用する画像
│   └── architecture.png     # システム構成図（画像形式）
├── infra/                   # インフラ定義 (Terraform)
│   ├── envs/                # 環境別設定
│   │   ├── dev/             # 開発環境 (Development)
│   │   │   ├── backend.tf   # tfstateのS3バックエンド設定（dev専用パス）
│   │   │   ├── main.tf      # 各モジュールの呼び出し
│   │   │   └── terraform.tfvars # dev環境用変数
│   │   └── prod/            # 本番環境 (Production)
│   │       ├── backend.tf   # tfstateのS3バックエンド設定（prod専用パス）
│   │       ├── main.tf      # 各モジュールの呼び出し
│   │       └── terraform.tfvars # prod環境用変数
│   └── modules/             # 再利用可能なコンポーネント
│       ├── dynamodb/        # DynamoDBリソース定義
│       ├── lambda/          # Lambda関数・IAMロール定義
│       └── sns/             # SNSトピック・Slack通知定義
├── scripts/                 # 自動化スクリプト
│   ├── setup-windows.ps1    # Windows側環境構築（OSレイヤー）
│   └── setup-wsl.sh         # WSL2(Ubuntu)側環境構築（パス・ツール設定）
├── src/                     # アプリケーションコード (Python)
│   ├── lambda_function.py   # 技術記事取得・要約・通知ロジック本体
│   └── requirements.txt     # Python依存ライブラリリスト
├── .gitignore               # Git除外設定（tfstate、.envなど）
└── README.md                # 本ドキュメント
```

## 構成図
## 開発環境の設計思想
- **再現性**: Dev Containersを採用し、どのマシンでも同一のTerraform/AWS CLIバージョンで動作することを保証。
- **自動化**: Windows/WSLそれぞれのセットアップスクリプトにより、環境構築の工数を最小化。

<h2 id="system-architecture">システム構成図</h2>

<p align="center">
  <img src="./images/architecture.png" alt="システム構成図" width="800">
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
