# 01. Windows側のセットアップ手順

[**Step 01: Windows (今ここ)**] -> [Step 02: WSL2]

このプロジェクトを動かすために必要な、Windows側の土台（WSL2, Docker, VS Code）を準備します。

## 1. WSL2 の有効化とリポジトリの取得
まず、Windows側でLinuxを動かす準備をし、設定スクリプトを手に入れます。

1. PowerShell を「管理者として実行」で開き、以下を実行します。
```powershell
wsl --install
```
2. 完了後、必ず PC を再起動してください。
3. 再起動後、Windowsキーを押して "Ubuntu" を検索して起動するか、PowerShellから以下を打ってターミナルを開きます。
```PowerShell
wsl
```
`> [!TIP]`
※もしUbuntuが起動しない場合は「wsl --install -d Ubuntu」を試してください。

4. ユーザー名を設定後、リポジトリをクローンします。
```bash
# Ubuntuのターミナルで実行
sudo apt update && sudo apt install -y git
mkdir -p ~/portfolio && cd ~/portfolio
git clone https://github.com/tabo-179/aws-terraform-portfolio.git .
```

## 2. 開発ツールの自動インストール (Windows側)
WSL(Ubuntu)側から Windows の PowerShell を呼び出して、一括インストールを実行します。

1. Ubuntuのターミナルで以下を実行してください。
```bash
cd ~/portfolio/scripts
powershell.exe -ExecutionPolicy RemoteSigned -File ./setup-windows.ps1
```
※ 実行中、Windows側で許可を求められたら「はい」を選択してください。

## 3. Docker Desktop の設定
1. Docker Desktop を起動し、[Settings] > [Resources] > [WSL Integration] を開く。
2. Ubuntu のスイッチを ON にして [Apply & Restart] をクリック。

---
👉 [次のステップ：02_setup-wsl.md へ進む](02_setup-wsl.md)
