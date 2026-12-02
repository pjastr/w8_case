"""Slides "Sesje i ciasteczka", "Ciasteczka – przykład".

The "logged in" state lives in the server session; the browser only keeps
its identifier – the PHPSESSID cookie.
"""
import pytest

from webtests.account import PASSWORD, log_in
from webtests.browser import create_driver
from webtests.config import SKLEPTO_URL
from webtests.pages import logged_in_as

pytestmark = pytest.mark.ui


def test_deleting_cookies_logs_out(sklep):
    log_in(sklep, PASSWORD)
    assert logged_in_as(sklep) == "Zalogowano: jan"
    sklep.delete_all_cookies()                     # "hard" log out
    sklep.refresh()
    assert logged_in_as(sklep) == ""


def test_second_browser_takes_over_the_session(sklep):
    log_in(sklep, PASSWORD)
    session = sklep.get_cookie("PHPSESSID")
    second = create_driver()
    try:
        second.get(f"{SKLEPTO_URL}/index.php")     # first the domain
        second.add_cookie({"name": "PHPSESSID", "value": session["value"]})
        second.get(f"{SKLEPTO_URL}/zamowienia.php")
        assert logged_in_as(second) == "Zalogowano: jan"   # no login form
    finally:
        second.quit()


def test_new_session_id_after_login(sklep):
    """session_regenerate_id(): the identifier changes when the state changes to L."""
    sklep.get(f"{SKLEPTO_URL}/logowanie.php")
    before = sklep.get_cookie("PHPSESSID")["value"]
    log_in(sklep, PASSWORD)
    assert sklep.get_cookie("PHPSESSID")["value"] != before
