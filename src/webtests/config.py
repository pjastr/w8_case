"""Application URLs, database settings and browser settings.

Every value can be overridden with an environment variable
(PyCharm: Run ▸ Edit Configurations ▸ Environment variables),
so a different port, host or database never requires changing the code.
"""
import os

SKLEPTO_URL = os.getenv("SKLEPTO_URL", "http://localhost/sklepto").rstrip("/")
INTERNET_URL = os.getenv("INTERNET_URL", "https://the-internet.herokuapp.com").rstrip("/")
WINDOW_SIZE = os.getenv("WINDOW_SIZE", "1280,900")     # the layout depends on it
TIMEOUT = float(os.getenv("TIMEOUT", "10"))            # ONE limit for explicit waits

# MySQL from XAMPP: user root without a password, database "sklepto"
DB_HOST = os.getenv("SKLEPTO_DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("SKLEPTO_DB_PORT", "3306"))
DB_NAME = os.getenv("SKLEPTO_DB_NAME", "sklepto")
DB_USER = os.getenv("SKLEPTO_DB_USER", "root")
DB_PASS = os.getenv("SKLEPTO_DB_PASS", "")


def headless() -> bool:
    """HEADLESS=1 – no browser window.

    Read on every call (not once at import), so the --headless option
    from tests/conftest.py can still switch it on.
    """
    return os.getenv("HEADLESS", "0") == "1"
