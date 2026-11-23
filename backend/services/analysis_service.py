"""注文異常の判定"""

from datetime import date


def analyze_order_data(order: dict, business_date: date) -> dict:
    # 出荷予定日を解析する
    scheduled_date = date.fromisoformat(order["scheduled_ship_date"])

    quantity = order["quantity"]
    available_stock = order["available_stock"]
    status = order["status"]

    # 不正な業務データを拒否する
    if quantity <= 0 or available_stock < 0:
        raise ValueError("注文数量または利用可能在庫の値が不正です。")

    if status not in {"pending", "shipped"}:
        raise ValueError("出荷状態が不正です。pendingまたはshippedを指定してください。")

    pending = status == "pending"

    # 当日の出荷予定は遅延扱いにしない
    overdue_days = (
        max((business_date - scheduled_date).days, 0)
        if pending
        else 0
    )

    # 出荷済み注文に現在の在庫を適用しない
    shortage_quantity = (
        max(quantity - available_stock, 0)
        if pending
        else 0
    )

    issues = []

    if overdue_days > 0:
        issues.append(
            {
                "code": "shipment_overdue",
                "label": "出荷遅延",
                "overdue_days": overdue_days,
            }
        )

    if shortage_quantity > 0:
        issues.append(
            {
                "code": "stock_shortage",
                "label": "在庫不足",
                "shortage_quantity": shortage_quantity,
            }
        )

    return {
        "order_id": order["order_id"],
        "business_date": business_date.isoformat(),
        "scheduled_ship_date": scheduled_date.isoformat(),
        "shipment_status": status,
        "quantity": quantity,
        "available_stock": available_stock,
        "overdue_days": overdue_days,
        "shortage_quantity": shortage_quantity,
        "is_abnormal": bool(issues),
        "issues": issues,
        "scope": "current_unshipped_orders",
    }