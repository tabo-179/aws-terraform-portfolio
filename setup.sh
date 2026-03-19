#!/bin/bash
# setup.sh: Storage-aware environment setup for AWS Portfolio

set -e

echo "--- 🛠️  Detecting Storage Configuration ---"

# 1. ストレージの判別
if [ -d "/mnt/d" ]; then
    # Dドライブが存在する場合
    echo "✅ D-drive detected. Using /mnt/d/projects for persistence."
    BASE_DIR="/mnt/d/projects/aws-terraform-portfolio"
else
    # Dドライブがない場合（彼女さんのPCなど）
    echo "ℹ️  D-drive not found. Using C-drive (WSL native storage)."
    BASE_DIR="$HOME/projects/aws-terraform-portfolio"
fi

# 2. ディレクトリの作成
mkdir -p "$BASE_DIR/.devcontainer"

# 3. シンボリックリンクの作成（常に ~/portfolio でアクセス可能にする）
# これにより、以降のコードでパスを意識する必要がなくなります（抽象化）
ln -sfn "$BASE_DIR" ~/portfolio
cd ~/portfolio

echo "✅ Project root is mapped to: $(readlink -f ~/portfolio)"

# 4. Dockerfile の作成 (ヒアドキュメント)
cat <<EOF > .devcontainer/Dockerfile
FROM mcr.microsoft.com/devcontainers/base:ubuntu
RUN apt-get update && apt-get install -y gnupg software-properties-common curl unzip \\
    && wget -O- https://apt.releases.hashicorp.com/gpg | gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg \\
    && echo "deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com \$(lsb_release -cs) main" | tee /etc/apt/sources.list.d/hashicorp.list \\
    && apt-get update && apt-get install -y terraform \\
    && curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip" \\
    && unzip awscliv2.zip && ./aws/install && rm -rf awscliv2.zip ./aws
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
        "ms-azuretools.vscode-docker"
      ]
    }
  },
  "remoteUser": "vscode"
}
EOF

echo "--- ✅ Setup Finished! ---"
echo "Project is ready at ~/portfolio"
