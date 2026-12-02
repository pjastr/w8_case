"""Shared fixtures and hooks for all tests.

pytest finds this file by itself – the tests never import it.
Fixture chain:  jan -> sklep -> driver   (db is independent)
"""
import os
import re

import pymysql
import pytest

from webtests.account import PASSWORD, log_in
from webtests.browser import create_driver
from webtests.config import DB_NAME, SKLEPTO_URL, headless
from webtests.db import connect
from webtests.pages import reset_database


def pytest_addoption(parser):
    """python -m pytest --headless – Chrome without a window (same as HEADLESS=1)."""
    parser.addoption("--headless", action="store_true",
                     help="run Chrome without a window (same as HEADLESS=1)")


def pytest_configure(config):
    if config.getoption("--headless"):
        os.environ["HEADLESS"] = "1"


def pytest_report_header(config):
    """First lines of the report: which application, database and browser mode were used."""
    return (f"SklepTO: {SKLEPTO_URL} | database: {DB_NAME} | "
            f"headless: {'yes' if headless() else 'no'}")


@pytest.fixture(scope="session")
def driver():
    """ONE browser for the whole run; the state is reset by the `sklep` fixture.

    Model tests (door, ATM, coverage) do not ask for it, so no browser starts for them.
    """
    drv = create_driver()
    yield drv
    drv.quit()


@pytest.fixture
def sklep(driver):
    """Browser + SklepTO in the INITIAL state of the model.

    1. install.php?reset=1 – sample data (accounts, jan's orders #1–#5),
    2. delete_all_cookies() – a new session, nobody logged in
       (the browser is shared, so the previous test may have logged in).
    """
    reset_database(driver)
    driver.delete_all_cookies()
    return driver


@pytest.fixture
def jan(sklep):
    """Fresh database and the user jan logged in (precondition of order tests)."""
    assert log_in(sklep, PASSWORD) == "Zalogowano jako jan."
    return sklep


@pytest.fixture
def db():
    """Database connection; when MySQL is not running – the test is SKIPPED."""
    try:
        connection = connect()
    except pymysql.err.OperationalError as error:
        pytest.skip(f"No connection to MySQL: {error}")
    yield connection
    connection.close()


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    """After a failed 'call' phase of a browser test saves reports/screenshots/<test>.png."""
    report = yield
    if report.when == "call" and report.failed:
        drv = item.funcargs.get("driver")
        if drv is not None:
            folder = item.config.rootpath / "reports" / "screenshots"
            folder.mkdir(parents=True, exist_ok=True)
            name = re.sub(r"[^\w.-]", "_", item.name) + ".png"   # [Z-P] -> _Z-P_ (Windows)
            try:
                drv.save_screenshot(str(folder / name))
            except Exception:   # e.g. a closed browser – the screenshot
                pass            # must not spoil the report
    return report
