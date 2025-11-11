import sqlite3

conn = sqlite3.connect('app.db')
cursor = conn.cursor()

# 获取所有表
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("Tables in database:")
for table in tables:
    print(f"- {table[0]}")

# 获取collectors表的结构
if any('collectors' in t for t in tables):
    print("\nStructure of collectors table:")
    cursor.execute("PRAGMA table_info(collectors);")
    columns = cursor.fetchall()
    for col in columns:
        print(f"- {col[1]}: {col[2]}")

conn.close()