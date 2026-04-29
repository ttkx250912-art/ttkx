from __future__ import annotations

import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

DB_DIR = Path(__file__).parent / "data"
DB_PATH = DB_DIR / "esports_agent.db"


def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(force: bool = False) -> None:
    """初始化 SQLite 数据库。force=True 时会重建演示数据。"""
    DB_DIR.mkdir(exist_ok=True)
    if force and DB_PATH.exists():
        DB_PATH.unlink()

    with connect_db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT,
                balance REAL NOT NULL DEFAULT 0,
                total_spent REAL NOT NULL DEFAULT 0,
                last_visit TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS seats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT NOT NULL,
                area TEXT NOT NULL,
                status TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS devices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT NOT NULL,
                area TEXT NOT NULL,
                status TEXT NOT NULL,
                use_hours INTEGER NOT NULL DEFAULT 0,
                last_maintenance TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                member_id INTEGER,
                seat_code TEXT,
                amount REAL NOT NULL,
                order_date TEXT NOT NULL,
                created_at TEXT NOT NULL,
                remark TEXT,
                FOREIGN KEY(member_id) REFERENCES members(id)
            );
            """
        )
        member_count = conn.execute("SELECT COUNT(*) AS total FROM members").fetchone()["total"]
        if member_count == 0:
            seed_data(conn)


def seed_data(conn: sqlite3.Connection) -> None:
    today = date.today()
    members = [
        ("张伟", "13800000001", 85.5, 1280.0, today.isoformat()),
        ("李娜", "13800000002", 16.0, 860.0, (today - timedelta(days=18)).isoformat()),
        ("王磊", "13800000003", 220.0, 3210.0, (today - timedelta(days=1)).isoformat()),
        ("赵敏", "13800000004", 8.0, 450.0, (today - timedelta(days=32)).isoformat()),
        ("陈浩", "13800000005", 52.0, 1980.0, (today - timedelta(days=5)).isoformat()),
        ("刘洋", "13800000006", 12.5, 730.0, (today - timedelta(days=15)).isoformat()),
        ("周杰", "13800000007", 310.0, 4100.0, (today - timedelta(days=2)).isoformat()),
        ("孙琪", "13800000008", 45.0, 960.0, (today - timedelta(days=9)).isoformat()),
    ]
    conn.executemany(
        "INSERT INTO members(name, phone, balance, total_spent, last_visit) VALUES (?, ?, ?, ?, ?)",
        members,
    )

    seats = []
    for i in range(1, 25):
        area = "大厅区" if i <= 12 else "包间区"
        status = "使用中" if i in [1, 2, 3, 5, 8, 13, 14, 18, 21, 22, 23] else "空闲"
        seats.append((f"A{i:02d}", area, status))
    conn.executemany("INSERT INTO seats(code, area, status) VALUES (?, ?, ?)", seats)

    devices = []
    for i in range(1, 25):
        area = "大厅区" if i <= 12 else "包间区"
        if i in [6, 17]:
            status = "待维修"
        elif i in [10, 21]:
            status = "需清理"
        else:
            status = "正常"
        use_hours = 260 + i * 18
        if i in [6, 17, 21]:
            use_hours += 220
        last_maintenance = (today - timedelta(days=(i * 3) % 45 + 5)).isoformat()
        devices.append((f"PC{i:02d}", area, status, use_hours, last_maintenance))
    conn.executemany(
        "INSERT INTO devices(code, area, status, use_hours, last_maintenance) VALUES (?, ?, ?, ?, ?)",
        devices,
    )

    # 构造最近 7 天的订单数据，方便 Agent 做经营分析。
    order_rows = []
    member_ids = [1, 2, 3, 4, 5, 6, 7, 8]
    hours = [10, 14, 16, 18, 19, 20, 21, 22]
    for day_offset in range(0, 7):
        order_date = today - timedelta(days=day_offset)
        for index, hour in enumerate(hours):
            # 今天多生成一些订单，展示效果更明显。
            if day_offset == 0 or index % 2 == 0:
                member_id = member_ids[(index + day_offset) % len(member_ids)]
                seat = f"A{((index + day_offset) % 24) + 1:02d}"
                amount = [18, 25, 32, 45, 58, 66, 80, 96][index]
                created_at = datetime.combine(order_date, datetime.min.time()).replace(
                    hour=hour, minute=(index * 7) % 60
                ).isoformat(sep=" ")
                order_rows.append((member_id, seat, amount, order_date.isoformat(), created_at, "上机消费"))
    conn.executemany(
        """
        INSERT INTO orders(member_id, seat_code, amount, order_date, created_at, remark)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        order_rows,
    )
    conn.commit()
