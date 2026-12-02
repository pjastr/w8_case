"""Slides "Blokada konta – model z dozorem" and "Blokada konta – co testować?".

Black box: only what the user sees (messages, admin panel).
States A0/A1/A2/Z/L are read by account_state() from admin.php.
"""
import pytest

from webtests.account import (PASSWORD, WRONG_PASSWORD, account_row,
                              account_state, log_in, unlock, walk_path)

pytestmark = pytest.mark.ui


def test_counter_messages_and_lock(sklep):
    # the guard [n < 2] / n++ and [n = 2] / lock – AWB on the counter n
    assert log_in(sklep, WRONG_PASSWORD) == "Błędny login lub hasło. Pozostało prób: 2."
    assert log_in(sklep, WRONG_PASSWORD) == "Błędny login lub hasło. Pozostało prób: 1."
    assert log_in(sklep, WRONG_PASSWORD) == "Konto zostało zablokowane po 3 nieudanych próbach."
    assert account_state(sklep) == "Z"


def test_locked_account_correct_password(sklep):
    # sample data: the account "zablokowany" is LOCKED from the start
    message = log_in(sklep, PASSWORD, login="zablokowany")
    assert message == "Konto jest zablokowane. Skontaktuj się z administratorem."
    assert account_state(sklep, "zablokowany") == "Z"      # still locked


def test_all_states(sklep):
    walk_path(sklep, "A0 P L W A0 B A1 B A2 B Z")         # 5/5 states


def test_unlock_in_admin_panel(sklep):
    walk_path(sklep, "A0 B A1 B A2 B Z")
    assert account_row(sklep) == (3, "LOCKED", True)
    assert unlock(sklep) == "Odblokowano konto jan."
    assert account_row(sklep) == (0, "ACTIVE", False)      # action n = 0
    assert log_in(sklep, PASSWORD) == "Zalogowano jako jan."
