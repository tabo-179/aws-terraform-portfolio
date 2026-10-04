# setup-windows.ps1

# 1. Check Administrator privileges
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Error "❌ Error: Please run PowerShell as Administrator."
    exit
}

Write-Host "--- Starting Windows Development Tools Setup ---" -ForegroundColor Cyan

# 2. Install tools via winget
$tools = @(
    "Microsoft.VisualStudioCode",
    "Docker.DockerDesktop",
    "Microsoft.PowerShell",
    "Git.Git"
)

foreach ($id in $tools) {
    # 1. 対象がすでにインストールされているかをwingetのリストから探す
    $installed = winget list --id $id --exact 2>$null
    
    # 2. 見つかった場合は、ローカル保護のためスキップする
    if ($installed) {
        Write-Host "Skipped: $id is already installed." -ForegroundColor Green
        continue
    }
    # 3. 入っていない場合のみインストールを実行する
    Write-Host "Installing: $id..." -ForegroundColor Yellow
    winget install --id $id --source winget --silent --accept-package-agreements --accept-source-agreements
}

# 3. VS Code 拡張機能を強制インストール
Write-Host "Installing VS Code Extensions..." -ForegroundColor Yellow
& code --install-extension ms-vscode-remote.remote-wsl --force
& code --install-extension ms-vscode-remote.remote-containers --force

Write-Host "`nSetup Completed!" -ForegroundColor Green
Write-Host "IMPORTANT: Start Docker Desktop and enable Ubuntu in [Settings] > [Resources] > [WSL Integration]." -ForegroundColor Yellow
