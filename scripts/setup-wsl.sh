#!/bin/bash
# setup-wsl.sh: Storage-aware & Security-hardened environment setup

# 実行環境がWSLかどうかをチェック
if ! grep -qi microsoft /proc/version; then
  echo "❌ このスクリプトはWSL(Ubuntu)内で実行してください。"
  exit 1
fi

set -e

echo "--- 🛡️  ストレージ構成とセキュリティ設定の同期を開始します ---"

# 1. ストレージの判別
if [ -d "/mnt/d" ]; then
    echo "✅ Dドライブを検出しました。/mnt/d/projects を使用します。"
    BASE_DIR="/mnt/d/projects/aws-terraform-portfolio"
else
    echo "ℹ️  Dドライブ未検出。WSLネイティブ領域を使用します。"
    BASE_DIR="$HOME/projects/aws-terraform-portfolio"
fi

# 2. ディレクトリの作成とリンク
mkdir -p "$BASE_DIR/.devcontainer"
ln -sfn "$BASE_DIR" ~/portfolio

# 3. WSL2 システム設定 (wsl.conf)
echo ""
echo "--- 🔐 システム権限設定の最適化 (wsl.conf) ---"
sudo bash -c 'cat <<EOF > /etc/wsl.conf
[network]
generateResolvConf = false

[automount]
options = "metadata,umask=22,fmask=11"
EOF'

# 4. DNSの固定設定
sudo rm -f /etc/resolv.conf
sudo bash -c 'echo "nameserver 8.8.8.8" > /etc/resolv.conf'
echo "✅ DNSおよびマウント権限設定を更新しました。"

# 5. 既存ファイルの権限を適正化 (ディレクトリ755, ファイル644)
echo "--- 📂 既存ファイルのパーミッションを適正化します ---"
find "$BASE_DIR" -type d -exec chmod 755 {} +
find "$BASE_DIR" -type f -exec chmod 644 {} +
chmod +x "$0"

# 6. ログイン時の自動移動設定を追加
echo "--- 🏎️  ログイン時の自動移動設定を追加します ---"
if ! grep -q "cd ~/portfolio" ~/.bashrc; then
  echo -e "\n# Move to portfolio directory on login\ncd ~/portfolio" >> ~/.bashrc
  echo "✅ .bashrc を更新しました。"
fi

echo ""
echo "--- ✨ セキュリティ設定を含むセットアップが完了しました！ ✨ ---"
echo "⚠️  重要: 設定を完全に反映させるため、以下の手順を必ず実行してください。"
echo "  1. Windows側で 'wsl --shutdown' を実行"
echo "  2. 再起動後、自動で ~/portfolio に移動することを確認"
echo "  3. 'ls -l' で権限が 755/644 になっているか確認"
echo "------------------------------------------------"
