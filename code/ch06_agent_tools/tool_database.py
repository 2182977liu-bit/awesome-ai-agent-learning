# tool_database.py
"""
数据库查询工具
使用 SQLite 演示数据库操作
"""
import sqlite3
import json


def init_demo_db():
    """初始化演示数据库"""
    conn = sqlite3.connect(":memory:")  # 使用内存数据库
    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT,
            price REAL,
            stock INTEGER
        )
    """)
    # 插入示例数据
    products = [
        ("Python 编程入门", "书籍", 59.9, 100),
        ("机械键盘", "电子产品", 299.0, 50),
        ("运动水杯", "生活用品", 39.9, 200),
        ("蓝牙耳机", "电子产品", 199.0, 80),
        ("AI Agent 开发实战", "书籍", 79.9, 30),
    ]
    conn.executemany(
        "INSERT INTO products (name, category, price, stock) VALUES (?, ?, ?, ?)",
        products,
    )
    conn.commit()
    return conn


# 全局数据库连接
db_conn = init_demo_db()


def query_database(sql: str) -> str:
    """
    执行 SQL 查询（只允许 SELECT 语句，保证安全）

    参数：
        sql: SQL 查询语句

    返回：
        查询结果的 JSON 字符串
    """
    try:
        # 安全检查：只允许 SELECT 语句
        sql_upper = sql.strip().upper()
        if not sql_upper.startswith("SELECT"):
            return "错误：只允许执行 SELECT 查询语句"

        cursor = db_conn.execute(sql)
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()

        # 转换为字典列表
        results = [dict(zip(columns, row)) for row in rows]

        if not results:
            return "查询结果为空"

        return json.dumps(results, ensure_ascii=False, indent=2)

    except Exception as e:
        return f"查询错误：{e}"


# 对应的工具定义
database_tool = {
    "type": "function",
    "function": {
        "name": "query_database",
        "description": (
            "查询产品数据库。"
            "数据库有一个 products 表，包含字段：id, name（名称）, category（类别）, price（价格）, stock（库存）。"
            "只支持 SELECT 查询。"
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "sql": {"type": "string", "description": "SQL SELECT 查询语句"},
            },
            "required": ["sql"],
        },
    },
}
