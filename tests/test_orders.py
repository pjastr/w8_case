"""Slides "Zamówienie w SklepTO", "Przejścia niepoprawne w aplikacji web",
"Zdarzenie przez adres URL", "Weryfikacja stanu przez UI".

Every test starts from the initial state: fixture `jan` = reset + login.
"""
import pytest

from webtests.orders import (NAMES, ORDER_IN_STATE, TRANSITIONS, action_get,
                             buttons, click_action, new_order, status)

pytestmark = pytest.mark.ui


def test_delivered_cannot_be_cancelled(jan):
    message = action_get(jan, 4, "anuluj")         # #4: DELIVERED
    assert message == "Niedozwolone przejście: Dostarczone → anuluj."
    assert status(jan, 4) == "DELIVERED"           # state unchanged


@pytest.mark.parametrize("state, action", list(TRANSITIONS))   # 0-switch: 5
def test_valid_transition_ui(jan, state, action):
    order_id, target = ORDER_IN_STATE[state], TRANSITIONS[(state, action)]
    message = click_action(jan, order_id, action)
    assert message == f"Zamówienie #{order_id}: {NAMES[state]} → {NAMES[target]}."
    assert status(jan, order_id) == target


# a few cells of the 15 empty ones – the full table is an exercise
@pytest.mark.parametrize("state, action", [
    ("NEW", "wyslij"),
    ("PAID", "dostarcz"),
    ("CANCELLED", "oplac"),
])
def test_invalid_transition_get(jan, state, action):
    order_id = ORDER_IN_STATE[state]
    message = action_get(jan, order_id, action)    # ONE invalid event per test
    assert message == f"Niedozwolone przejście: {NAMES[state]} → {action}."
    assert status(jan, order_id) == state          # state unchanged


@pytest.mark.parametrize("state", ["NEW", "PAID", "DELIVERED"])
def test_buttons_of_allowed_actions_only(jan, state):
    expected = {a for (s, a) in TRANSITIONS if s == state}
    assert buttons(jan, ORDER_IN_STATE[state]) == expected   # EXACTLY these


@pytest.mark.parametrize("path", [
    pytest.param("NEW oplac PAID wyslij SHIPPED dostarcz DELIVERED", id="full"),
    pytest.param("NEW oplac PAID anuluj CANCELLED", id="cancel-paid"),
])
def test_path_of_a_new_order(jan, path):
    steps = path.split()
    order_id = new_order(jan, "55.50")
    assert status(jan, order_id) == steps[0]
    for i in range(1, len(steps), 2):
        click_action(jan, order_id, steps[i])
        assert status(jan, order_id) == steps[i + 1], steps[:i + 2]
    assert buttons(jan, order_id) == set()         # final state: no actions
