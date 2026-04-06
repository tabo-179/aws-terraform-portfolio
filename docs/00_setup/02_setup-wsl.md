# 02. WSL2内部のセットアップ手順

[Step 01: Windows (完了)] ➔ [**Step 02: WSL2 (今ここ)**] -> [Step 03: Docker]

Windows側の準備ができたら、Ubuntu（Linux）の内部環境を最適化します。

## 1. セットアップスクリプトの実行
Windowsキーを押して "Ubuntu" を検索して起動するか、PowerShellから以下を打ってターミナルを開きます。
```PowerShell
wsl
```
※もしUbuntuが起動しない場合は「wsl --install -d Ubuntu」を試してください。
Ubuntuのターミナルを起動したら、以下のコマンドを順番に実行してください。

1. **パッケージの更新**
```bash
sudo apt update && sudo apt upgrade -y
```

自動設定スクリプトの実行

# portfolio ディレクトリ内で実行
```bash
bash ~/portfolio/scripts/setup-wsl.sh
```
2. 設定の完全反映 (重要)
設定をシステムに覚えさせるため、WSLを一度再起動します。

Windows側のPowerShell を開き、以下を実行します。

```PowerShell
wsl --shutdown
```
再び Ubuntu を起動してください。自動で ~/portfolio に移動していれば成功です。

3. 開発コンテナの起動
Ubuntu上で VS Code を開きます。

```Bash
code .
```
VS Code起動後、右下に 「Reopen in Container」 と出たらクリックしてください。

---
👉 [次のステップ：03_setup-docker.md へ進む](03_setup-docker.md)
