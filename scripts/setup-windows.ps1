# setup-windows.ps1
# 実行方法: PowerShellを「管理者として実行」し、このファイルを実行してください。

# 1. 管理者権限のチェック (インストールには必須です)
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Error "❌ このスクリプトは『管理者として実行』する必要があります。PowerShellを右クリックして開き直してください。"
    exit
}

Write-Host "--- 🖥️  Windows 開発ツールのインストールを開始します ---" -ForegroundColor Cyan

# 2. wingetによる一括インストール
# --accept-package-agreements: 途中の「規約に同意しますか？」という確認をスキップします
$tools = @(
    "Microsoft.VisualStudioCode",
    "Docker.DockerDesktop",
    "Microsoft.PowerShell",
    "Git.Git"
)

foreach ($id in $tools) {
    Write-Host "📦 Installing: $id..." -ForegroundColor Yellow
    winget install --id $id --source winget --silent --accept-package-agreements --accept-source-agreements
}

# 3. VS Code 拡張機能のインストール (WSLとDev Containers)
Write-Host "🔌 Installing VS Code Extensions..." -ForegroundColor Yellow
& code --install-extension ms-vscode-remote.remote-wsl --force
& code --install-extension ms-vscode-remote.remote-containers --force

Write-Host "`n✅ インストール作業が完了しました。" -ForegroundColor Green
Write-Host "⚠️  重要: Docker Desktopを起動し、[Settings] > [Resources] > [WSL Integration] でUbuntuを有効にしてください。" -ForegroundColor Yellow
