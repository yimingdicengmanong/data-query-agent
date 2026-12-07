"""数据库层：SQLite 示例业务库 + schema 读取 + 查询执行。"""

import random
import sqlite3
from pathlib import Path
from typing import List, Tuple

DB_PATH = Path(__file__).parent.parent / "data" / "ecommerce.db"


def _seed() -> None:
    """创建示例电商数据库（products / customers / orders）。"""
    DB_PATH.parent.mkdir(exist_ok=True, parents=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""CREATE TABLE IF NOT EXISTS products (
        product_id INTEGER PRIMARY KEY,
        name TEXT,
        category TEXT,
        price REAL
    )""")
    cur.execute("""CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER PRIMARY KEY,
        name TEXT,
        city TEXT,
        region TEXT
    )""")
    cur.execute("""CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        product_id INTEGER,
        order_date TEXT,
        quantity INTEGER,
        amount REAL
    )""")

    products = [
        ("iPhone 15", "手机数码", 5999), ("小米 14", "手机数码", 4299),
        ("MacBook Air", "电脑办公", 8999), ("ThinkPad X1", "电脑办公", 9999),
        ("AirPods Pro", "影音娱乐", 1899), ("Sony 耳机", "影音娱乐", 2499),
        ("Apple Watch", "智能穿戴", 2999), ("小米手环", "智能穿戴", 249),
        ("机械键盘", "电脑配件", 499), ("罗技鼠标", "电脑配件", 199),
        ("65W 充电器", "电脑配件", 129), ("显示器 27寸", "电脑办公", 1999),
    ]
    cur.execute("DELETE FROM products")
    cur.executemany("INSERT INTO products VALUES (?,?,?,?)",
                    [(i + 1, p[0], p[1], p[2]) for i, p in enumerate(products)])

    customers = [
        ("张伟", "北京", "华北"), ("李娜", "上海", "华东"), ("王强", "广州", "华南"),
        ("刘洋", "深圳", "华南"), ("陈静", "杭州", "华东"), ("杨帆", "成都", "西南"),
        ("赵敏", "武汉", "华中"), ("孙磊", "南京", "华东"), ("周杰", "西安", "西北"),
        ("吴倩", "重庆", "西南"), ("郑爽", "北京", "华北"), ("冯刚", "上海", "华东"),
        ("蒋丽", "广州", "华南"), ("沈腾", "成都", "西南"), ("韩雪", "长沙", "华中"),
    ]
    cur.execute("DELETE FROM customers")
    cur.executemany("INSERT INTO customers VALUES (?,?,?,?)",
                    [(i + 1, c[0], c[1], c[2]) for i, c in enumerate(customers)])

    random.seed(42)
    cur.execute("DELETE FROM orders")
    orders = []
    months = ["2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11"]
    for i in range(1, 121):
        customer_id = random.randint(1, len(customers))
        product_id = random.randint(1, len(products))
        month = random.choice(months)
        day = random.randint(1, 28)
        quantity = random.randint(1, 3)
        price = products[product_id - 1][2]
        amount = round(price * quantity, 2)
        orders.append((i, customer_id, product_id, f"{month}-{day:02d}", quantity, amount))
    cur.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?)", orders)

    conn.commit()
    conn.close()


def init_db() -> None:
    if not DB_PATH.exists():
        _seed()


def get_connection() -> sqlite3.Connection:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_schema() -> str:
    """返回数据库 schema 描述（表名 + 字段 + 示例数据量）。"""
    conn = get_connection()
    parts = []
    tables = [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
    )]
    for table in tables:
        cols = conn.execute(f"PRAGMA table_info({table})").fetchall()
        col_str = ", ".join(f"{c[1]} {c[2]}" for c in cols)
        count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        parts.append(f"表 {table} ({count} 行): {col_str}")
    conn.close()
    return "\n".join(parts)


def run_sql(sql: str) -> Tuple[List[str], List[Tuple]]:
    """执行 SQL，返回 (列名列表, 行列表)。"""
    conn = get_connection()
    cur = conn.execute(sql)
    rows = cur.fetchall()
    cols = [d[0] for d in cur.description] if cur.description else []
    conn.close()
    return cols, [tuple(r) for r in rows]
