"""注文サービスをAgentツールにする"""

import json
import logging
import sqlite3

from langchain.tools import tool

# ローカルとVercelのパッケージ構成に対応
if __package__ == "backend.tools":
    from ..services.order_service import find_order
else:
    from services.order_service import find_order


@tool
def get_order(order_id: str) -> str:
    """注文番号で模擬注文を検索する

    order_id: ORD-001 の形式
    """

    normalized = order_id.strip().upper()

    try:
        order = find_order(normalized)
        result = {
            "status": "found" if order else "not_found",
            "order_id": normalized,
            "order": order,
            "data_source": "demo",
        }
    except ValueError:
        result = {
            "status": "invalid_input",
            "order_id": normalized,
            "message": "注文番号は ORD-001 の形式で入力してください。",
        }
    except sqlite3.Error:
        # 内部エラーの詳細はログだけに残す
        logging.getLogger(__name__).exception("注文照会ツールの実行に失敗しました。")
        result = {
            "status": "unavailable",
            "order_id": normalized,
            "message": "注文データを取得できませんでした。しばらくしてから再度お試しください。",
        }

    return json.dumps(result, ensure_ascii=False)