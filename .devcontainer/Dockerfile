FROM mcr.microsoft.com/devcontainers/base:ubuntu

RUN apt-get update && apt-get install -y gnupg software-properties-common curl unzip python3-pip python3-venv
RUN wget -O- https://apt.releases.hashicorp.com/gpg | gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg
RUN echo "deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" | tee /etc/apt/sources.list.d/hashicorp.list
RUN apt-get update && apt-get install -y terraform
RUN curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip" && unzip awscliv2.zip && ./aws/install && rm -rf awscliv2.zip ./aws

# TFLintのインストール
RUN curl -sSL https://github.com/terraform-linters/tflint/releases/latest/download/tflint_linux_amd64.zip -o tflint.zip && \
    unzip tflint.zip -d /usr/local/bin/ && \
    rm tflint.zip

# tfsecのインストール
RUN curl -sSL https://github.com/aquasecurity/tfsec/releases/latest/download/tfsec-linux-amd64 -o /usr/local/bin/tfsec && \
    chmod +x /usr/local/bin/tfsec

# Ruffのインストール（コンテナ内で直接使えるようにする）
RUN pip install ruff --break-system-packages

# Pythonの仮想環境を作成
RUN python3 -m venv /opt/venv
ENV PATH="/opt/venv/bin:${PATH}"

# 既存のrequirements.txtをインストール
COPY src/requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt
