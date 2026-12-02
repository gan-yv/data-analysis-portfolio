"""
按顺序执行 queries/ 目录下所有 .sql 文件，并打印前若干行结果。
用于快速验证 SQL 正确性，也方便面试前自查。

运行：
    python -X utf8 02_sql_database/run_queries.py
"""
from pathlib import Path
import sqlite3

BASE = Path(__file__).resolve().parent
DB = BASE / "data" / "ecommerce.db"
QUERY_DIR = BASE / "queries"

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row   # 让查询结果支持按列名访问
cur = conn.cursor()

for sql_file in sorted(QUERY_DIR.glob("*.sql")):
    sql = sql_file.read_text(encoding="utf-8").strip()
    # 第一行通常是用 -- 写的查询说明
    first_line = next((l for l in sql.splitlines() if l.strip() and not l.strip().startswith("--")), "")
    print("=" * 70)
    print("执行:", sql_file.name)
    cur.execute(sql)
    rows = cur.fetchall()
    cols = [d[0] for d in cur.description] if cur.description else []
    print("列:", cols)
    for r in rows[:10]:
        print(dict(r))
    if len(rows) > 10:
        print(f"... 共 {len(rows)} 行，此处省略")
    print()

conn.close()
