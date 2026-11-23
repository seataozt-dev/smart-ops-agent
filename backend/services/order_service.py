"""注文照会サービス"""

import re
import sqlite3
from contextlib import closing
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parents[1] / "data" / "logistics.db"


def find_order(order_id: str, database_path: Path = DATABASE_PATH) -> dict | None:

    normalized = order_id.strip().upper()
    if not re.fullmatch(r"ORD-\d{3}", normalized):
        raise ValueError("注文番号は ORD-001 の形式で入力してください。")

    with closing(
        sqlite3.connect(
            database_path.resolve().as_uri() + "?mode=ro", uri=True)
            ) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            "SELECT order_id, customer_name, product_name, quantity, available_stock, "
            "warehouse_name, scheduled_ship_date, status FROM orders WHERE order_id = ?",
            (normalized,),
        ).fetchone()
    return dict(row) if row else None
