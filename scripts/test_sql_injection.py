
import json
import sqlite3

# In-memory database: nothing is written to disk.
db = sqlite3.connect(":memory:")

db.execute("""
CREATE TABLE orders (
    id TEXT PRIMARY KEY,
    quantity INTEGER NOT NULL,
    shipping_method TEXT NOT NULL,
    pickup_json TEXT
)
""")

malicious_text = "' OR 1=1 --"

pickup = {
    "place_id": "hu350",
    "operator_id": "foxpost",
    "name": malicious_text,
    "address": malicious_text,
}

pickup_json = json.dumps(pickup, ensure_ascii=False)

# Similar parameterized insertion pattern used by the application.
db.execute(
    """
    INSERT INTO orders
    (id, quantity, shipping_method, pickup_json)
    VALUES (?, ?, ?, ?)
    """,
    ("test-order-001", 1, "locker", pickup_json),
)

stored = db.execute(
    "SELECT pickup_json FROM orders WHERE id = ?",
    ("test-order-001",),
).fetchone()

assert stored is not None

stored_pickup = json.loads(stored[0])

assert stored_pickup["name"] == malicious_text
assert stored_pickup["address"] == malicious_text

# Verify that the SQL-looking text did not alter the table.
table_count = db.execute(
    "SELECT COUNT(*) FROM orders"
).fetchone()[0]

assert table_count == 1

print("[PASS] SQL-like text stored unchanged")
print("[PASS] SQL-like text did not alter the SQL query")
print("[PASS] Database table remains intact")
print("[PASS] Exactly one test record exists")

db.close()
