"""業務ルール検索ツール"""

import json
import logging

from langchain.tools import tool

if __package__ == "backend.tools":
    from ..rag.vectorstore import search_rules
else:
    from rag.vectorstore import search_rules


@tool
def search_business_rules(query: str) -> str:
    """業務手順書から関連規定を検索する

    query: 対応方法や規定についての具体的な質問。
    注文番号は不要です
    結果は候補文書であり、回答の正しさを保証しません。
    """

    try:
        sources = search_rules(query)
        result = {
            "status": "retrieved",
            "sources": sources,
            "notice": "検索結果は候補です。質問の根拠となる内容が含まれている場合にのみ引用してください。",
        }
    except Exception:
        # 取得失敗を「規定なし」と混同しない
        logging.getLogger(__name__).exception("業務規定の検索に失敗しました。")
        result = {
            "status": "unavailable",
            "sources": [],
            "notice": "業務規定を検索できませんでした。検索索引とAPIの接続設定を確認してください。",
        }

    return json.dumps(result, ensure_ascii=False)