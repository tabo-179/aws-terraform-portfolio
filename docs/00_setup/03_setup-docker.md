# 03. Dockerのセットアップ手順

[Step 01: Windows (完了)](01_setup-windows.md) -> [Step 02: WSL2 (完了)](02_setup-wsl.md) ➔ [**Step 03: Docker (今ここ)**]

Ubuntu（Linux）の内部環境を最適化したら、terraformを利用するためのコンテナ（Docker）を準備します。

## 1. Docker Desktop の起動
Dockerは手動で立ち上げる必要があります。

Windowsで「Docker Desktop」を起動します。

右下のタスクバーにあるクジラアイコンが「緑色（Running）」になるまで待ちます。

Tips: [Settings] > [General] > "Start Docker Desktop when you log in" をONにすれば、次から自動起動します。

## 2. プロジェクトの起動（連動開始）
Ubuntu（WSL）を開き、プロジェクトフォルダへ移動します（スクリプトのおかげで、開いた瞬間 ~/portfolio にいるはずです）。

以下のコマンドで VS Code を開きます。

```
code .
```
ここがポイント！
VS Codeが開くと、右下に 「Reopen in Container（コンテナで開き直す）」 という通知が出るので、それをクリックします。

通知が出ない場合は、左下の青いマーク >< をクリックし、Dev Containers: Reopen in Container を選んでください。

## 3. 開発スタート
コンテナの起動が完了すると、VS Code内のターミナルが自動的に Linux 環境になります。
VS Code内のターミナル（Ctrl + @）でterraform -v や aws --version を打って、ツールが使えることを確認してください。

あとはコードを書くだけです！


💡 よくある疑問

Q. 次からはどうやって開けばいい？

A. 一度上記の手順で開くと、次からは Windows側でVS Codeのアイコンをクリックするだけ で、「WSL接続 ➔ コンテナ起動」まで自動で連動して開くようになります。
（Docker Desktopの起動だけは忘れないでください）。

Q. Dockerファイル（Dockerfile）を自分でビルドする必要はある？

A. いいえ！VS Codeの「Dev Containers」機能が、devcontainer.json を読み取って自動的に Dockerfile から環境をビルドしてくれます。
手動で docker build を打つ必要はありません。

👉 [前のステップ：02_setup-wsl.md へ戻る](02_setup-wsl.md)

👉 [次のステップ：01_remote_backend_setup.md へ進む](../10_bootstrap/01_remote_backend_setup.md)