# 02. WSL2内部のセットアップ手順

[Step 01: Windows (完了)](01_setup-windows.md) ➔ [**Step 02: WSL2 (今ここ)**] -> [Step 03: Docker](03_setup-docker.md)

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

- 再び Ubuntu を起動してください。以下2点を確認します。
1. 自動で ~/portfolio に移動しているか確認
1. `ls -l` で権限が 755/644 になっているか確認

### 自動で ~/portfolio に移動しているか確認
Ubuntuを開いたとき、初期位置が `~/portfolio` になっていればOK

### フォルダがすべて「755」になっているか確認する
- 以下コマンドを実行して、何も表示されなければOK（＝すべてのフォルダが755になっている）
  - .git などを除外して「755以外」のファイルを探すコマンド
```
find . -path '*/.*' -prune -o -type d ! -perm 755 -print
```

### ファイルがすべて「644」になっているか確認する
- 以下コマンドを実行して、何も表示されなければOK（＝すべてのファイルが644になっている）
  - .git などを除外して「644以外」のファイルを探すコマンド
  - ただし `./scripts/setup-wsl.sh` が検出されるのはOK（このスクリプトは「644以外」のため）
```
find . -path '*/.*' -prune -o -type f ! -perm 644 -print
```


3. 開発コンテナの起動
Ubuntu上で VS Code を開きます。

```Bash
code .
```
VS Code起動後、右下に 「Reopen in Container」 と出たらクリックしてください。

---
👉 [前のステップ：01_setup-windows.md へ戻る](01_setup-windows.md)

👉 [次のステップ：03_setup-docker.md へ進む](03_setup-docker.md)
