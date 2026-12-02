"""Slides "Weryfikacja stanu przez bazę" – what a gray-box test can see.

    python examples/db_peek.py
Prints the hidden state: users (counter, status) and the order history.
Needs MySQL from XAMPP (Start next to MySQL); database name: SKLEPTO_DB_NAME.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # import from src/

from webtests.db import connect                      # noqa: E402

connection = connect()
with connection.cursor() as cursor:
    cursor.execute("SELECT login, failed_attempts, status FROM users ORDER BY id")
    print("users (login, failed_attempts, status):")
    for row in cursor.fetchall():
        print("  ", row)
    cursor.execute("SELECT id, status FROM orders ORDER BY id")
    print("orders (id, status):")
    for row in cursor.fetchall():
        print("  ", row)
    cursor.execute("SELECT order_id, z_statusu, na_status, czas FROM order_history ORDER BY id")
    rows = cursor.fetchall()
    print(f"order_history ({len(rows)} rows):")
    for row in rows:
        print("  ", row)
connection.close()
