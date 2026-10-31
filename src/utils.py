from pathlib import Path


def load_template(template_path: str | Path) -> str:
    """
    テンプレートファイルをUTF-8で読み込む。

    Args:
        template_path: 読み込むテンプレートファイルのパス。

    Returns:
        str: 読み込んだテンプレート文字列。

    Raises:
        FileNotFoundError: 指定されたファイルが存在しない場合。
        UnicodeDecodeError: ファイルの文字コードがUTF-8として不正な場合。
        OSError: ファイルの読み込みに失敗した場合。
    """
    try:
        return Path(template_path).read_text(encoding="utf-8")
    except FileNotFoundError as e:
        raise FileNotFoundError(f"テンプレートファイルが見つかりません: {template_path}") from e
    except UnicodeDecodeError as e:
        raise UnicodeDecodeError(
            e.encoding,
            e.object,
            e.start,
            e.end,
            f"テンプレートファイルの文字コードが不正です: {template_path}",
        ) from e
    except OSError as e:
        raise OSError(f"テンプレートファイルの読み込みに失敗しました: {template_path}") from e


def render_template(template: str, values: dict[str, str]) -> str:
    """
    テンプレート文字列に辞書の値を埋め込む。
    Args:
        template: 値を埋め込むテンプレート文字列。
        values: テンプレート内の変数名と埋め込む値を対応させた辞書。

    Returns:
        str: 値を埋め込んだテンプレート文字列。

    Raises:
        KeyError: テンプレート内の変数名に対応するキーが辞書に存在しない場合。
        ValueError: テンプレートの書式が不正な場合。
    """
    return template.format(**values)
