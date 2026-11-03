# 01. Windows側のセットアップ手順

[**Step 01: Windows (今ここ)**]-> [Step 02: WSL2](02_setup-wsl.md) -> [Step 03: Docker](03_setup-docker.md)

このプロジェクトを動かすために必要な、Windows側の土台（WSL2, Docker, VS Code）を準備します。

- 手順
    - 1. WSL2 の確認（入っていなければインストール）
    - 2. Ubuntu の確認（入っていなければインストール）
    - 3. デフォルトをUbuntuに設定する
    - 4. （Ubuntu環境への）リポジトリのクローン
    - 5. Windows側への必要ツールのインストール
    - 6. Docker Desktop の設定
    
最終的に以下の状態（Ubuntuが起動する設定）を目指します。


| NAME           | STATE   | VERSION |
| -------------- | ------- | ------- |
| docker-desktop | Stopped | 2       |
| * Ubuntu       | Stopped | 2       |

（イメージ図）
![docs01_setup_image_1.png](./docs01_setup_image_1.png)



## 1. WSL2 の確認（入っていなければインストール）
WSL2が有効になっているか確認します。

### WSL2 の確認
- Windowsの **PowerShell** を開き、以下のコマンドを実行します。
- 判定: 「既定のバージョン: 2」と表示されるか、何らかのWSL環境が稼働していればOKです。エラーになる場合は未インストールです。
```powershell
wsl -l -v
```

### WSL2 のインストール手順（未インストールの場合）
管理者権限でPowerShellまたはターミナルを開き、以下のコマンドを実行してPCを再起動します。

```powershell
wsl --install
```

## 2. Ubuntu の確認（入っていなければインストール）
- Windowsの **PowerShell** を開き、以下のコマンドを実行します。
- 判定: 一覧の中に Ubuntu という名前が表示されていれば導入済みです。docker-desktop しかない場合は未インストールです。

```powershell
wsl -l -v
```

### Ubuntu のインストール手順（未インストールの場合）
- 管理者権限でPowerShellまたはターミナルを開き、以下のコマンドを実行してPCを再起動（必須）します。
- ※途中で、Ubuntu用の「新しいユーザー名（Enter new UNIX username）」と「パスワード」を決めるように求められるので、忘れないものを設定してください（パスワード入力中は画面に文字が表示されませんが、入力できていれば進みます）。

```powershell
wsl --install -d Ubuntu
```

## 3. デフォルトをUbuntuに設定する
- Windowsの **PowerShell** を開き、以下のコマンドを実行します。
```powershell
wsl -l -v
```

- 以下のように（「Ubuntu」があり `*` が付いている）になっていればOK。

| NAME           | STATE   | VERSION |
| -------------- | ------- | ------- |
| docker-desktop | Stopped | 2       |
| * Ubuntu       | Stopped | 2       |

- もし `*` が別のものについている場合、以下のコマンドを実行して切り替えてください。

```powershell
wsl --set-default Ubuntu
```

## 4. （Ubuntu環境への）リポジトリのクローン
- Windowsキーを押して "Ubuntu" を検索して起動するか、PowerShellから以下を打ってUbuntuのターミナルを開きます。
```PowerShell
wsl
```

- Ubuntuのターミナルで以下をそれぞれ実行します
  - `sudo apt update` の実行後、Ubuntuの仮想領域にGitをインストール
  ```
  sudo apt update && sudo apt install -y git
  ```
  - ホーム直下に作業フォルダ（`portfolio`）を作ってその中に移動
  ```
  mkdir -p ~/portfolio && cd ~/portfolio
  ```
  - 今いるフォルダ（`portfolio`）の中にクローンする
  ```
  git clone https://github.com/tabo-179/aws-terraform-portfolio.git .
  ```


### クローンに失敗する場合
GitHubのパスワードを入れても以下でクローン失敗する場合、GitHubの自分のプロフィールのページでパーソナルアクセストークンを作成し、その値を入力する必要がある。
```
remote: Invalid username or token. Password authentication is not supported for Git operations.
fatal: Authentication failed for 'https://github.com/tabo-179/aws-terraform-portfolio.git/'
```

### GitHubのパーソナルアクセストークンの作成方法
1. ブラウザでGitHubにログイン
1. 右上の自分のアイコンをクリックして [Settings]（設定） を開く
1. 左側メニューの一番下にある [Developer settings] をクリック
1. [Personal access tokens] から [Tokens (classic)] を選択し、右上にある [Generate new token] ＞ [Generate new token (classic)] をクリック
1. Note（メモ欄）に「WSL Git」など任意の名前を入力する
1. Expiration（有効期限）で期限を設定する（30日や無期限など好みで）
1. 権限リストの中から repo （リポジトリへのフルアクセス）という項目にチェックを入れる


## 5. Windows側への必要ツールのインストール
- インストールする内容は [/scripts/setup-windows.ps1](/scripts/setup-windows.ps1) に記載のもの
- WindowsでPowerShellを管理者権限で開き、以下を実行する
  - ネットワーク越し（WSL領域）でも実行できるように Bypass を指定してある
  - ※ 実行中、Windows側で許可を求められたら「はい」を選択
```PowerShell
powershell.exe -ExecutionPolicy Bypass -File "\\wsl.localhost\Ubuntu\home\mu\portfolio/scripts/setup-windows.ps1"
```

## 6. Docker Desktop の設定
1. Docker Desktop を起動する
  - ※初回起動時のアンケートは適当でOK
  - ※サインイン画面は「Continue without signing in」でスキップ可能ですが、将来的に自作イメージを公開する場合はアカウント作成を推奨します。
1. ホーム画面の歯車アイコンから、[Settings] > [Resources] > [WSL Integration] を開く。
1. Ubuntu のスイッチを ON にして [Apply & Restart] をクリック。


---
👉 [次のステップ：02_setup-wsl.md へ進む](02_setup-wsl.md)
