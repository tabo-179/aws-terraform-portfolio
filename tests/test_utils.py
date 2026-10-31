from pathlib import Path

import pytest

import src.utils as utils


def test_load_template_success(tmp_path: Path) -> None:
    """テンプレートファイルを正常に読み込めること。"""

    # テンプレートファイルを作成
    template_file = tmp_path / "template.txt"
    template_file.write_text("Hello {name}", encoding="utf-8")

    result = utils.load_template(template_file)

    assert result == "Hello {name}"


def test_load_template_file_not_found(tmp_path: Path) -> None:
    """テンプレートファイルが存在しない場合、FileNotFoundErrorが発生すること。"""

    # 存在しないファイルのパスを指定
    template_file = tmp_path / "not_found.txt"

    with pytest.raises(
        FileNotFoundError,
        match="テンプレートファイルが見つかりません",
    ):
        utils.load_template(template_file)


def test_load_template_unicode_decode_error(tmp_path: Path) -> None:
    """テンプレートファイルの文字コードが不正な場合、UnicodeDecodeErrorが発生すること。"""

    # UTF-8として不正なバイト列を持つファイルを作成
    template_file = tmp_path / "template.txt"
    template_file.write_bytes(b"\xff\xfe\xfa")

    with pytest.raises(
        UnicodeDecodeError,
        match="テンプレートファイルの文字コードが不正です",
    ):
        utils.load_template(template_file)


def test_load_template_os_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """テンプレートファイルの読み込みでOSエラーが発生した場合、OSErrorが発生すること。"""

    # ファイルパスを作成
    template_file = tmp_path / "template.txt"

    # ファイル読み込み時にOSErrorが発生するようにモック
    def mock_read_text(self: Path, encoding: str | None = None) -> str:
        raise OSError("読み込みエラー")

    monkeypatch.setattr(Path, "read_text", mock_read_text)

    with pytest.raises(
        OSError,
        match="テンプレートファイルの読み込みに失敗しました",
    ):
        utils.load_template(template_file)


def test_render_template_success() -> None:
    """テンプレート文字列に辞書の値を正常に埋め込めること。"""

    # テンプレート文字列を作成
    template = "記事タイトル：{title}\n投稿者：{user_id}"

    # 埋め込む値を作成
    values = {
        "title": "Python入門",
        "user_id": "user123",
    }

    result = utils.render_template(template, values)

    assert result == "記事タイトル：Python入門\n投稿者：user123"


def test_render_template_key_error() -> None:
    """テンプレート内の変数に対応するキーが存在しない場合、KeyErrorが発生すること。"""

    # テンプレート文字列を作成
    template = "記事タイトル：{title}\n投稿者：{user_id}"

    # user_idを含まない辞書を作成
    values = {
        "title": "Python入門",
    }

    with pytest.raises(KeyError):
        utils.render_template(template, values)


def test_render_template_invalid_format() -> None:
    """テンプレートの書式が不正な場合、ValueErrorが発生すること。"""

    # 閉じ波括弧がないテンプレート文字列を作成
    template = "記事タイトル：{title"

    values = {
        "title": "Python入門",
    }

    with pytest.raises(ValueError):
        utils.render_template(template, values)
