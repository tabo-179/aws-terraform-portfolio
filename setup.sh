#!/bin/bash
# setup.sh: Storage-aware environment setup for AWS Portfolio (User-friendly version)

set -e

echo "--- 🛠️  ストレージ構成の検出を開始します ---"

# 1. ストレージの判別
if [ -d "/mnt/d" ]; then
    echo "✅ Dドライブを検出しました。永続化のために /mnt/d/projects を使用します。"
    BASE_DIR="/mnt/d/projects/aws-terraform-portfolio"
else
    echo "ℹ️  Dドライブが見つかりません。Cドライブ（WSLネイティブ領域）を使用します。"
    BASE_DIR="$HOME/projects/aws-terraform-portfolio"
fi

# 2. ディレクトリの作成とリンク
mkdir -p "$BASE_DIR/.devcontainer"
ln -sfn "$BASE_DIR" ~/portfolio
cd ~/portfolio
echo "✅ プロジェクトルートをマッピングしました: $(readlink -f ~/portfolio)"

# 3. DNSの固定設定（sudo実行の予告を追加）
echo ""
echo "--- 🌐 WSL2のネットワーク設定を最適化します ---"
echo "💡 これからシステム設定を変更するため、パスワードの入力を求められます。"
echo "   wslユーザーのパスワードを入力して Enter を押してください。"
echo "------------------------------------------------"

# wsl.conf の設定
sudo bash -c 'cat <<EOF > /etc/wsl.conf
[network]
generateResolvConf = false
EOF'

# resolv.conf の固定
sudo rm -f /etc/resolv.conf
sudo bash -c 'echo "nameserver 8.8.8.8" > /etc/resolv.conf'
echo "✅ DNS設定を Google Public DNS (8.8.8.8) に固定しました。"

# 4. Dockerfile の作成 (tflint / tfsec 追加済)
cat <<EOF > .devcontainer/Dockerfile
FROM mcr.microsoft.com/devcontainers/base:ubuntu
RUN apt-get update && apt-get install -y gnupg software-properties-common curl unzip \\
    && wget -O- https://apt.releases.hashicorp.com/gpg | gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg \\
    && echo "deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com \$(lsb_release -cs) main" | tee /etc/apt/sources.list.d/hashicorp.list \\
    && apt-get update && apt-get install -y terraform \\
    && curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip" \\
    && unzip awscliv2.zip && ./aws/install && rm -rf awscliv2.zip ./aws \\
    && curl -s https://raw.githubusercontent.com/terraform-linters/tflint/master/install_linux.sh | bash \\
    && curl -s https://raw.githubusercontent.com/aquasecurity/tfsec/master/scripts/install_linux.sh | bash
EOF

# 5. devcontainer.json の作成
cat <<EOF > .devcontainer/devcontainer.json
{
  "name": "AWS-Terraform-Env",
  "build": { "dockerfile": "Dockerfile" },
  "customizations": {
    "vscode": {
      "extensions": [
        "hashicorp.terraform",
        "tflinter.tflint",
        "amazonwebservices.aws-toolkit-vscode",
        "ms-azuretools.vscode-docker",
        "tfsec.tfsec"
      ]
    }
  },
  "remoteUser": "vscode"
}
EOF

echo ""
echo "--- ✨ すべてのセットアップが完了しました！ ✨ ---"
echo "⚠️  重要: DNS設定を反映させるために、WSLの再起動が必要です。"
echo "  1. WindowsのPowerShell（またはターミナル）を開いてください。"
echo "  2. 'wsl --shutdown' を実行してください。"
echo "  3. その後、'wsl -d Ubuntu' を実行して再度開き直してください。"
echo "------------------------------------------------"
echo "プロジェクトの準備が整いました。あとはAWSの開通を待つだけです！"
