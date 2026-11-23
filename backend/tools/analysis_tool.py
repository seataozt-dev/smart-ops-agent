"""Agent用の異常分析ツール"""

import json
import logging
import re
import sqlite3
from datetime import date

from langchain.tools import tool

if __package__ == "backend.tools":
    from ..services.order_service import find_order
    from ..services.analysis_service import analyze_order_data
else:
    from services.order_service import find_order
    from services.analysis_service import analyze_order_data


@tool
def analyze_order(
    order_id: str,
    business_date: str = "2026-11-21",
) -> str:
    """注文の出荷遅延と在庫不足を判定する

    order_id: ORD-001 の形式
    business_date: YYYY-MM-DD。ディフォルト：2026-11-21。
    注文データはツールが取得するため、先にget_orderを呼ぶ必要はありません。
    """

    normalized = order_id.strip().upper()
    result = {
        "order_id": normalized,
        "data_source": "demo",
    }

    # 日付形式と実在する日付を検証
    try:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", business_date):
            raise ValueError("分析基準日の日付形式が正しくありません。")
        reference_date = date.fromisoformat(business_date)
    except ValueError:
        result.update(
            status="invalid_input",
            message="分析基準日は YYYY-MM-DD の形式で、実在する日付を入力してください。",
        )
        return json.dumps(result, ensure_ascii=False)

    try:
        order = find_order(normalized)
    except ValueError:
        result.update(
            status="invalid_input",
            message="注文番号は ORD-001 の形式で入力してください。",
        )
        return json.dumps(result, ensure_ascii=False)
    except sqlite3.Error:
        logging.getLogger(__name__).exception("異常分析に必要な注文データの取得に失敗しました。")
        result.update(
            status="unavailable",
            message="注文データを取得できませんでした。しばらくしてから再度お試しください。",
        )
        return json.dumps(result, ensure_ascii=False)

    if order is None:
        result.update(
            status="not_found",
            message="該当する注文が見つかりません。注文番号を確認してください。",
        )
        return json.dumps(result, ensure_ascii=False)

    try:
        analysis = analyze_order_data(order, reference_date)
    except (ValueError, KeyError, TypeError):
        logging.getLogger(__name__).exception("異常分析の対象データに不整合があります。")
        result.update(
            status="unavailable",
            message="注文データに不整合があるため、分析できません。データの内容を確認してください。",
        )
        return json.dumps(result, ensure_ascii=False)

    # foundは取得成功を示し、異常の有無とは区別する
    result.update(
        status="found",
        order=order,
        analysis=analysis,
    )
    return json.dumps(result, ensure_ascii=False)