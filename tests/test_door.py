"""Slides "Model jako dane", "Test jako sekwencja zdarzeń",
"Przejścia niepoprawne – parametryzacja" – the door, no browser."""
import itertools

import pytest

from statemachine.door import Door, InvalidTransition


@pytest.mark.parametrize("path", [
    pytest.param("Otwarte zamknij Zamknięte zarygluj Zaryglowane "
                 "odrygluj Zamknięte otwórz Otwarte", id="0-switch"),
    pytest.param("Otwarte zamknij Zamknięte otwórz Otwarte", id="short"),
])
def test_path(path):
    steps = path.split()
    door = Door()
    assert door.state == steps[0]
    for i in range(1, len(steps), 2):
        door.event(steps[i])
        assert door.state == steps[i + 1], steps[:i + 2]   # which step failed


# how to reach each source state from the initial state
REACH = {"Otwarte": [], "Zamknięte": ["zamknij"],
         "Zaryglowane": ["zamknij", "zarygluj"]}
ALL_PAIRS = list(itertools.product(Door.STATES, Door.EVENTS))   # 3 × 4 = 12 cells
INVALID = [p for p in ALL_PAIRS if p not in Door.TRANSITIONS]    # 12 - 4 = 8


@pytest.mark.parametrize("state, event", INVALID)
def test_invalid_transition(state, event):
    door = Door()
    for e in REACH[state]:              # reach the source state
        door.event(e)
    with pytest.raises(InvalidTransition):
        door.event(event)               # ONE invalid transition per test
    assert door.state == state          # the state did not change


def test_state_table_has_8_empty_cells():
    assert (len(ALL_PAIRS), len(Door.TRANSITIONS), len(INVALID)) == (12, 4, 8)
