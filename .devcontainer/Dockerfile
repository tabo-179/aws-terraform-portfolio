FROM mcr.microsoft.com/devcontainers/base:ubuntu

#RUN apt-get update && apt-get install -y gnupg software-properties-common curl unzip python3-pip python3-venv
RUN apt-get update && apt-get install -y \
    gnupg software-properties-common curl unzip \
    python3-pip python3-venv \
    && rm -rf /var/lib/apt/lists/*
# uvをインストール
RUN python3 -m pip install uv --break-system-packages
# Pythonのインストール先を共有ディレクトリにする
ENV UV_PYTHON_INSTALL_DIR=/opt/python
# Python 3.15.1をインストール
RUN uv python install 3.15.1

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

# Python 3.15.1の仮想環境を作成
RUN uv venv --python 3.15.1 /opt/venv

# vscodeユーザーからも利用できるようにする
RUN chmod -R a+rX /opt/python /opt/venv

# 仮想環境を優先
ENV PATH="/opt/venv/bin:${PATH}"

# 仮想環境にpipをインストール
RUN uv pip install --python /opt/venv/bin/python "pip==26.2.2"

# 既存のrequirements.txtをインストール
COPY src/requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt

# Ruffを仮想環境にインストール
RUN python -m pip install ruff
