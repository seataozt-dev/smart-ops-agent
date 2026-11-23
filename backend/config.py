"""設定の読み込み"""

import os
from pathlib import Path

from dotenv import load_dotenv


# 起動ディレクトリに依存しない
ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(ENV_PATH, override=False)


class ConfigurationError(Exception):
    """設定不足"""


def get_model_settings() -> tuple[str, str]:
    # 環境変数を優先する
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINIAPI_MODEL", "gemini-3.6-flash").strip()

    if not api_key:
        raise ConfigurationError("GEMINI_API_KEYが設定されていません。環境変数を確認してください。")

    if not model:
        raise ConfigurationError("GEMINIAPI_MODELが空です。使用するモデル名を設定してください。")

    return api_key, model
