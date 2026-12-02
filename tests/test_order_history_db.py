"""Gray box: the action of every transition = a row in order_history."""
import pytest

from webtests.db import history
from webtests.orders import action_get, click_action, new_order

pytestmark = [pytest.mark.ui, pytest.mark.db]


def test_history_of_the_full_path(jan, db):
    order_id = new_order(jan, "70.00")
    for action in ["oplac", "wyslij", "dostarcz"]:
        click_action(jan, order_id, action)
    assert history(db, order_id) == [("NEW", "PAID"),
                                     ("PAID", "SHIPPED"),
                                     ("SHIPPED", "DELIVERED")]


def test_invalid_transition_leaves_no_entry(jan, db):
    action_get(jan, 4, "anuluj")          # DELIVERED -> anuluj: rejected
    assert history(db, 4) == []
