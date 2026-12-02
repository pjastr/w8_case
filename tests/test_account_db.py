"""Slides "Weryfikacja stanu przez bazę", "Test szarej skrzynki – przykład",
"Ustawianie stanu przez bazę" – event through the UI, state in MySQL."""
import pytest

from webtests.account import WRONG_PASSWORD, account_state, log_in
from webtests.db import account, set_failed_attempts

pytestmark = [pytest.mark.ui, pytest.mark.db]


def test_lock_in_database(sklep, db):
    for _ in range(3):
        log_in(sklep, WRONG_PASSWORD)
    assert account(db, "jan") == (3, "LOCKED")


def test_counter_after_one_wrong_password(sklep, db):
    assert account(db, "jan") == (0, "ACTIVE")       # hidden state before
    log_in(sklep, WRONG_PASSWORD)
    assert account(db, "jan") == (1, "ACTIVE")       # hidden state after


def test_state_set_through_database(sklep, db):
    set_failed_attempts(db, "jan", 2)                 # shortcut: A0 -> A2
    assert account_state(sklep) == "A2"
    assert log_in(sklep, WRONG_PASSWORD) == ("Konto zostało zablokowane "
                                             "po 3 nieudanych próbach.")
