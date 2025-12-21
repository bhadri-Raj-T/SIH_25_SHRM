import sqlite3

conn = sqlite3.connect("DigitalHealthRecord.db")
cursor = conn.cursor()

# List all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("📋 Tables in DB:", tables)

# Print schema for each table
for table in tables:
    table_name = table[0]
    print(f"\n🔎 Schema for {table_name}:")
    cursor.execute(f"PRAGMA table_info({table_name});")
    for col in cursor.fetchall():
        print(col)

conn.close()
