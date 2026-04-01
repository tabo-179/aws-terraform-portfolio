# AWS Terraform Portfolio

このプロジェクトは、Terraformを使用してAWS上にポートフォリオインフラを構築するプロジェクトです。

## 開発環境の始め方
1. docs内のセットアップ手順を参考に、自分のPCに環境を構築する。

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
