# 01. Windows側のセットアップ手順

[**Step 01: Windows (今ここ)**] ➔ [Step 02: WSL2]

このプロジェクトを動かすために必要な、Windows側の土台（WSL2, Docker, VS Code）を準備します。

## 1. WSL2 の有効化 (初回のみ)
Windows上でLinuxを動かすための機能を有効にします。すでに入っている場合は飛ばしてOKです。

1. **PowerShell** を「管理者として実行」で開きます。
2. 以下のコマンドを実行します。
```powershell
wsl --install
```
完了後、必ず PC を再起動してください。

再起動後、Ubuntuの黒い画面が開くので、ユーザー名とパスワードを設定してください。

2. 開発ツールの自動インストール
一括インストールスクリプトを使用して、必要なソフトを導入します。

再び PowerShell を「管理者として実行」で開きます。

プロジェクトの scripts フォルダへ移動し、スクリプトを実行します。

```powershell
cd (プロジェクトを置いたパス)\scripts
.\setup-windows.ps1
```
※ エラーが出る場合は Set-ExecutionPolicy RemoteSigned -Scope Process を先に実行してください。

3. Docker Desktop の設定
Docker Desktop を起動し、右上の歯車アイコン (Settings) をクリック。

[Resources] > [WSL Integration] を開く。

Ubuntu のスイッチを ON にして [Apply & Restart] をクリック。

👉 次のステップ：02_setup-wsl.md へ進む
