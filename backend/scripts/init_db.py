"""模擬データベースを生成する。既存DBは上書きしない。"""

import sqlite3
from contextlib import closing
from pathlib import Path


def initialize(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(f"データベースが既に存在するため、作成を中止しました。既存ファイルは変更していません：{path}")
    # すべて架空のデモデータ
    with closing(sqlite3.connect(path)) as connection:
        with connection:
            connection.execute("""
                CREATE TABLE orders (
                    order_id TEXT PRIMARY KEY,
                    customer_name TEXT NOT NULL,
                    product_name TEXT NOT NULL,
                    quantity INTEGER NOT NULL CHECK(quantity > 0),
                    available_stock INTEGER NOT NULL CHECK(available_stock >= 0),
                    warehouse_name TEXT NOT NULL,
                    scheduled_ship_date TEXT NOT NULL,
                    status TEXT NOT NULL CHECK(status IN ('pending', 'shipped'))
                )
            """)
            connection.executemany(
                "INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    ("ORD-001", "デモ商事A", "梱包資材セット", 20, 50, "東京デモ倉庫", "2026-11-25", "pending"),
                    ("ORD-002", "デモ販売B", "業務用モニター", 10, 15, "大阪デモ倉庫", "2026-11-18", "pending"),
                    ("ORD-003", "デモ工業C", "交換用フィルター", 30, 8, "東京デモ倉庫", "2026-11-24", "pending"),
                    ("ORD-004", "デモ物流D", "保管ボックス", 12, 40, "名古屋デモ倉庫", "2026-11-19", "shipped"),
                ],
            )


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "data" / "logistics.db"
    initialize(target)
    print(f"データベースを作成しました：{target}")
