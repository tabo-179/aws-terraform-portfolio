import csv
from pathlib import Path

import pytest

import src.storage.tsv_client as tsv_client


def test_initialize_tsv_file_not_exists(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """
    TSVファイルが存在しない場合、新規作成してヘッダーを書き込むこと。

    Args:
        tmp_path: pytestが提供する一時ディレクトリのパス。
        monkeypatch: テスト対象の変数を一時的に置き換えるfixture。
    """
    monkeypatch.setattr(
        tsv_client,
        "LOCAL_TSV_PATH",
        tmp_path / "{table_name}.tsv",
    )
    tsv_path = tmp_path / "articles.tsv"
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}

    tsv_client.initialize_tsv(app_settings)

    assert tsv_path.exists()

    with tsv_path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.reader(file, delimiter="\t")
        header = next(reader)

    assert header == [
        "article_id",
        "title",
        "url",
        "created_at",
        "summary",
        "expires_at",
    ]


def test_initialize_tsv_file_exists(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TSVファイルが既に存在する場合、既存の内容が変更されないこと。

    Args:
        tmp_path: pytestが提供する一時ディレクトリのパス。
        monkeypatch: テスト対象の変数を一時的に置き換えるfixture。
    """
    monkeypatch.setattr(
        tsv_client,
        "LOCAL_TSV_PATH",
        tmp_path / "{table_name}.tsv",
    )
    tsv_path = tmp_path / "articles.tsv"
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}

    original_content = (
        # ヘッダー
        "article_id\t"
        "title\t"
        "url\t"
        "created_at\t"
        "summary\t"
        "expires_at\n"
        # データ行
        "test_id\t"
        "テスト記事\t"
        "https://qiita.com/test\t"
        "2026-11-04\t"
        "テスト要約\t"
        "1794000000\n"
    )
    tsv_path.write_text(original_content, encoding="utf-8")

    tsv_client.initialize_tsv(app_settings)

    assert tsv_path.exists()
    assert tsv_path.read_text(encoding="utf-8") == original_content


def test_initialize_tsv_raises_os_error_when_directory_not_exists(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TSVファイルの保存先パスが存在しない場合、OSErrorが発生すること。

    Args:
        tmp_path: pytestが提供する一時ディレクトリのパス。
        monkeypatch: テスト対象の変数を一時的に置き換えるfixture。
    """
    monkeypatch.setattr(
        tsv_client,
        "LOCAL_TSV_PATH",
        tmp_path / "not_exists" / "{table_name}.tsv",
    )
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}

    with pytest.raises(OSError, match="TSVファイルの初期化に失敗しました"):
        tsv_client.initialize_tsv(app_settings)


def test_read_tsv_returns_list_of_dicts(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TSVファイルの内容をlist[dict]形式で読み込めること。

    Args:
        tmp_path: pytestが提供する一時ディレクトリのパス。
        monkeypatch: テスト対象の変数を一時的に置き換えるfixture。
    """
    monkeypatch.setattr(
        tsv_client,
        "LOCAL_TSV_PATH",
        tmp_path / "{table_name}.tsv",
    )
    tsv_path = tmp_path / "articles.tsv"
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}

    with tsv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, delimiter="\t")
        writer.writerow(tsv_client.TSV_COLUMNS)
        writer.writerow(
            [
                "test_id_1",
                "テスト記事1",
                "https://qiita.com/test1",
                "2026-11-01",
                "テスト要約1",
                "1794000000",
            ]
        )
        writer.writerow(
            [
                "test_id_2",
                "テスト記事2",
                "https://qiita.com/test2",
                "2026-11-02",
                "テスト要約2",
                "1794086400",
            ]
        )

    result = tsv_client.read_tsv(app_settings)

    assert result == [
        {
            "article_id": "test_id_1",
            "title": "テスト記事1",
            "url": "https://qiita.com/test1",
            "created_at": "2026-11-01",
            "summary": "テスト要約1",
            "expires_at": "1794000000",
        },
        {
            "article_id": "test_id_2",
            "title": "テスト記事2",
            "url": "https://qiita.com/test2",
            "created_at": "2026-11-02",
            "summary": "テスト要約2",
            "expires_at": "1794086400",
        },
    ]


def test_read_tsv_returns_empty_list_when_no_data(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TSVファイルにデータ行が存在しない場合、空のリストを返すこと。

    Args:
        tmp_path: pytestが提供する一時ディレクトリのパス。
        monkeypatch: テスト対象の変数を一時的に置き換えるfixture。
    """
    monkeypatch.setattr(
        tsv_client,
        "LOCAL_TSV_PATH",
        tmp_path / "{table_name}.tsv",
    )
    tsv_path = tmp_path / "articles.tsv"
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}

    with tsv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, delimiter="\t")
        writer.writerow(tsv_client.TSV_COLUMNS)

    result = tsv_client.read_tsv(app_settings)

    assert result == []


def test_read_tsv_raises_file_not_found_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TSVファイルが存在しない場合、FileNotFoundErrorが発生すること。

    Args:
        tmp_path: pytestが提供する一時ディレクトリのパス。
        monkeypatch: テスト対象の変数を一時的に置き換えるfixture。
    """
    monkeypatch.setattr(
        tsv_client,
        "LOCAL_TSV_PATH",
        tmp_path / "{table_name}.tsv",
    )
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}

    with pytest.raises(
        FileNotFoundError,
        match="TSVファイルが見つかりません",
    ):
        tsv_client.read_tsv(app_settings)


def test_read_tsv_raises_os_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TSVファイルの読み込みに失敗した場合、OSErrorが発生すること。

    Args:
        tmp_path: pytestが提供する一時ディレクトリのパス。
        monkeypatch: テスト対象の変数を一時的に置き換えるfixture。
    """
    monkeypatch.setattr(
        tsv_client,
        "LOCAL_TSV_PATH",
        tmp_path / "{table_name}.tsv",
    )
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}

    tsv_path = tmp_path / "articles.tsv"
    tsv_path.write_text("\t".join(tsv_client.TSV_COLUMNS) + "\n", encoding="utf-8")

    def raise_os_error(*args: object, **kwargs: object) -> None:
        """ファイルの読み込み時にOSErrorを発生させる。"""
        raise OSError("テスト用の読み込みエラー")

    monkeypatch.setattr(Path, "open", raise_os_error)

    with pytest.raises(
        OSError,
        match="TSVファイルの読み込みに失敗しました",
    ):
        tsv_client.read_tsv(app_settings)


def test_read_tsv_raises_value_error_when_file_is_empty(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TSVファイルが完全に空の場合、ValueErrorが発生すること。

    Args:
        tmp_path: pytestが提供する一時ディレクトリのパス。
        monkeypatch: テスト対象の変数を一時的に置き換えるfixture。
    """
    monkeypatch.setattr(
        tsv_client,
        "LOCAL_TSV_PATH",
        tmp_path / "{table_name}.tsv",
    )
    tsv_path = tmp_path / "articles.tsv"
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}

    tsv_path.touch()

    with pytest.raises(
        ValueError,
        match="TSVファイルが空です。初期化処理を確認してください",
    ):
        tsv_client.read_tsv(app_settings)


def test_exists_article_returns_true_when_article_exists(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    指定した記事IDがTSVファイルに存在する場合、Trueを返すこと。

    Args:
        tmp_path: pytestが提供する一時ディレクトリのパス。
        monkeypatch: テスト対象の変数を一時的に置き換えるfixture。
    """
    monkeypatch.setattr(
        tsv_client,
        "LOCAL_TSV_PATH",
        tmp_path / "{table_name}.tsv",
    )
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}
    article_id = "12345"

    tsv_path = tmp_path / "articles.tsv"
    with tsv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=tsv_client.TSV_COLUMNS,
            delimiter="\t",
        )
        writer.writeheader()
        writer.writerow(
            {
                "article_id": article_id,
                "title": "テスト記事",
                "url": "https://qiita.com/test/items/12345",
                "created_at": "2026-11-05T10:00:00+09:00",
                "summary": "テスト要約",
                "expires_at": "1793850000",
            }
        )

    result = tsv_client.exists_article(article_id, app_settings)

    assert result is True


def test_exists_article_returns_false_when_article_not_exists(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    指定した記事IDがTSVファイルに存在しない場合、Falseを返すこと。

    Args:
        tmp_path: pytestが提供する一時ディレクトリのパス。
        monkeypatch: テスト対象の変数を一時的に置き換えるfixture。
    """
    monkeypatch.setattr(
        tsv_client,
        "LOCAL_TSV_PATH",
        tmp_path / "{table_name}.tsv",
    )
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}
    article_id = "99999"

    tsv_path = tmp_path / "articles.tsv"
    with tsv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=tsv_client.TSV_COLUMNS,
            delimiter="\t",
        )
        writer.writeheader()
        writer.writerow(
            {
                "article_id": "12345",
                "title": "テスト記事",
                "url": "https://qiita.com/test/items/12345",
                "created_at": "2026-11-05T10:00:00+09:00",
                "summary": "テスト要約",
                "expires_at": "1793850000",
            }
        )

    result = tsv_client.exists_article(article_id, app_settings)

    assert result is False


def test_exists_article_returns_false_when_tsv_has_no_data(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TSVファイルにヘッダー以外のデータがない場合、Falseを返すこと。

    Args:
        tmp_path: pytestが提供する一時ディレクトリのパス。
        monkeypatch: テスト対象の変数を一時的に置き換えるfixture。
    """
    monkeypatch.setattr(
        tsv_client,
        "LOCAL_TSV_PATH",
        tmp_path / "{table_name}.tsv",
    )
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}
    article_id = "12345"

    tsv_path = tmp_path / "articles.tsv"
    with tsv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, delimiter="\t")
        writer.writerow(tsv_client.TSV_COLUMNS)

    result = tsv_client.exists_article(article_id, app_settings)

    assert result is False


def test_exists_article_raises_file_not_found_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TSVファイルが存在しない場合、FileNotFoundErrorが発生すること。

    Args:
        tmp_path: pytestが提供する一時ディレクトリのパス。
        monkeypatch: テスト対象の変数を一時的に置き換えるfixture。
    """
    monkeypatch.setattr(
        tsv_client,
        "LOCAL_TSV_PATH",
        tmp_path / "{table_name}.tsv",
    )
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}
    article_id = "12345"

    with pytest.raises(
        FileNotFoundError,
        match="TSVファイルが見つかりません",
    ):
        tsv_client.exists_article(article_id, app_settings)


def test_write_tsv_appends_article(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TSVファイルに記事データを追記できること。

    Args:
        tmp_path: pytestが提供する一時ディレクトリのパス。
        monkeypatch: テスト対象の変数を一時的に置き換えるfixture。
    """
    monkeypatch.setattr(
        tsv_client,
        "LOCAL_TSV_PATH",
        tmp_path / "{table_name}.tsv",
    )
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}
    article = {
        "article_id": "12345",
        "title": "テスト記事",
        "url": "https://qiita.com/test/items/12345",
        "created_at": "2026-11-05T10:00:00+09:00",
        "summary": "テスト要約",
        "expires_at": "1793850000",
    }

    tsv_path = tmp_path / "articles.tsv"
    with tsv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, delimiter="\t")
        writer.writerow(tsv_client.TSV_COLUMNS)

    tsv_client.write_tsv(article, app_settings)

    result = tsv_client.read_tsv(app_settings)
    assert result == [article]


def test_write_tsv_preserves_existing_data(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    既存の記事データを保持したまま、新しい記事を追記できること。

    Args:
        tmp_path: pytestが提供する一時ディレクトリのパス。
        monkeypatch: テスト対象の変数を一時的に置き換えるfixture。
    """
    monkeypatch.setattr(
        tsv_client,
        "LOCAL_TSV_PATH",
        tmp_path / "{table_name}.tsv",
    )
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}

    existing_article = {
        "article_id": "12345",
        "title": "既存の記事",
        "url": "https://qiita.com/test/items/12345",
        "created_at": "2026-11-05T10:00:00+09:00",
        "summary": "既存記事の要約",
        "expires_at": "1793850000",
    }
    new_article = {
        "article_id": "67890",
        "title": "新しい記事",
        "url": "https://qiita.com/test/items/67890",
        "created_at": "2026-11-05T11:00:00+09:00",
        "summary": "新しい記事の要約",
        "expires_at": "1793850000",
    }

    tsv_path = tmp_path / "articles.tsv"
    with tsv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=tsv_client.TSV_COLUMNS,
            delimiter="\t",
        )
        writer.writeheader()
        writer.writerow(existing_article)

    tsv_client.write_tsv(new_article, app_settings)

    result = tsv_client.read_tsv(app_settings)
    assert result == [existing_article, new_article]


def test_write_tsv_raises_os_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TSVファイルへの書き込みに失敗した場合、OSErrorが発生すること。

    Args:
        tmp_path: pytestが提供する一時ディレクトリのパス。
        monkeypatch: テスト対象の変数を一時的に置き換えるfixture。
    """
    monkeypatch.setattr(
        tsv_client,
        "LOCAL_TSV_PATH",
        tmp_path / "{table_name}.tsv",
    )
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}
    article = {
        "article_id": "12345",
        "title": "テスト記事",
        "url": "https://qiita.com/test/items/12345",
        "created_at": "2026-11-05T10:00:00+09:00",
        "summary": "テスト要約",
        "expires_at": "1793850000",
    }

    def raise_os_error(*args: object, **kwargs: object) -> None:
        """ファイルのopenにOSErrorを発生させる。"""
        raise OSError("テスト用の書き込みエラー")

    monkeypatch.setattr(Path, "open", raise_os_error)

    with pytest.raises(
        OSError,
        match="TSVファイルへの書き込みに失敗しました",
    ):
        tsv_client.write_tsv(article, app_settings)


def test_save_article_initializes_tsv_when_file_not_exists(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TSVファイルが存在しない場合、初期化して記事を保存できること。

    Args:
        tmp_path: pytestが提供する一時ディレクトリのパス。
        monkeypatch: テスト対象の変数を一時的に置き換えるfixture。
    """
    monkeypatch.setattr(
        tsv_client,
        "LOCAL_TSV_PATH",
        tmp_path / "{table_name}.tsv",
    )
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}
    article = {
        "article_id": "12345",
        "title": "テスト記事",
        "url": "https://qiita.com/test/items/12345",
        "created_at": "2026-11-05T10:00:00+09:00",
        "summary": "テスト要約",
        "expires_at": "1793850000",
    }

    save_result = tsv_client.save_article(article, app_settings)
    assert save_result is True

    tsv_path = tmp_path / "articles.tsv"
    assert tsv_path.exists()

    result = tsv_client.read_tsv(app_settings)
    assert result == [article]


def test_save_article_appends_article_when_file_exists(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TSVファイルが存在する場合、既存データを保持したまま記事を追加保存できること。

    Args:
        tmp_path: pytestが提供する一時ディレクトリのパス。
        monkeypatch: テスト対象の変数を一時的に置き換えるfixture。
    """
    monkeypatch.setattr(
        tsv_client,
        "LOCAL_TSV_PATH",
        tmp_path / "{table_name}.tsv",
    )
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}

    existing_article = {
        "article_id": "12345",
        "title": "既存の記事",
        "url": "https://qiita.com/test/items/12345",
        "created_at": "2026-11-05T10:00:00+09:00",
        "summary": "既存記事の要約",
        "expires_at": "1793850000",
    }
    new_article = {
        "article_id": "67890",
        "title": "新しい記事",
        "url": "https://qiita.com/test/items/67890",
        "created_at": "2026-11-05T11:00:00+09:00",
        "summary": "新しい記事の要約",
        "expires_at": "1793850000",
    }

    tsv_path = tmp_path / "articles.tsv"
    with tsv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=tsv_client.TSV_COLUMNS,
            delimiter="\t",
        )
        writer.writeheader()
        writer.writerow(existing_article)

    save_result = tsv_client.save_article(new_article, app_settings)
    assert save_result is True

    result = tsv_client.read_tsv(app_settings)
    assert result == [existing_article, new_article]


def test_save_article_raises_os_error_when_initialization_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TSVファイルの初期化に失敗した場合、OSErrorが発生すること。

    Args:
        monkeypatch: テスト対象の関数を一時的に置き換えるfixture。
    """
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}
    article = {
        "article_id": "12345",
        "title": "テスト記事",
        "url": "https://qiita.com/test/items/12345",
        "created_at": "2026-11-05T10:00:00+09:00",
        "summary": "テスト要約",
        "expires_at": "1793850000",
    }

    def raise_os_error(app_settings: dict) -> None:
        raise OSError("テスト用の初期化エラー")

    monkeypatch.setattr(
        tsv_client,
        "initialize_tsv",
        raise_os_error,
    )

    with pytest.raises(OSError, match="テスト用の初期化エラー"):
        tsv_client.save_article(article, app_settings)


def test_save_article_raises_os_error_when_writing_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TSVファイルへの書き込みに失敗した場合、OSErrorが発生すること。

    Args:
        monkeypatch: テスト対象の関数を一時的に置き換えるfixture。
    """
    app_settings = {"DYNAMODB_TABLE_NAME": "articles"}
    article = {
        "article_id": "12345",
        "title": "テスト記事",
        "url": "https://qiita.com/test/items/12345",
        "created_at": "2026-11-05T10:00:00+09:00",
        "summary": "テスト要約",
        "expires_at": "1793850000",
    }

    def dummy_initialize_tsv(app_settings: dict) -> None:
        """初期化処理（TSVが無ければ作成）を行わずに終了"""
        return None

    monkeypatch.setattr(
        tsv_client,
        "initialize_tsv",
        dummy_initialize_tsv,
    )

    def raise_os_error(article: dict[str, str], app_settings: dict) -> None:
        raise OSError("テスト用の書き込みエラー")

    monkeypatch.setattr(
        tsv_client,
        "write_tsv",
        raise_os_error,
    )

    with pytest.raises(OSError, match="テスト用の書き込みエラー"):
        tsv_client.save_article(article, app_settings)
