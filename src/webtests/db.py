"""Access to the SklepTO database – gray-box tests (PyMySQL)."""
import pymysql

from webtests.config import DB_HOST, DB_NAME, DB_PASS, DB_PORT, DB_USER


def connect():
    # autocommit=True: every query sees fresh data written by the application
    return pymysql.connect(host=DB_HOST, port=DB_PORT, user=DB_USER,
                           password=DB_PASS, database=DB_NAME,
                           autocommit=True)


def account(connection, login: str) -> tuple[int, str]:
    """(failed_attempts, status) from the users table."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT failed_attempts, status FROM users"
                       " WHERE login = %s", (login,))
        return cursor.fetchone()


def set_failed_attempts(connection, login: str, attempts: int) -> None:
    """Shortcut to a state: writes the counter directly into the database."""
    with connection.cursor() as cursor:
        cursor.execute("UPDATE users SET failed_attempts = %s"
                       " WHERE login = %s", (attempts, login))


def history(connection, order_id: int) -> list[tuple[str, str]]:
    """Transitions [(from_status, to_status), …] from order_history."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT z_statusu, na_status FROM order_history"
                       " WHERE order_id = %s ORDER BY id", (order_id,))
        return list(cursor.fetchall())
