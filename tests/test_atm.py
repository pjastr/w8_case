"""Slides "Bankomat – testy" and "Przykład: brak resetu licznika" – no browser.

Atm keeps a counter (hidden state). The paths are written in the unfolded
model (P1/P2/P3), so the counter is checked after every event.
"""
import pytest

from statemachine.atm import Atm
from statemachine.coverage import steps
from statemachine.door import InvalidTransition


def walk(model, path):
    assert model.state == path.split()[0]
    for source, event, target in steps(path):
        model.event(event)
        assert model.state == target, f"{source} –{event}→ expected {target}, is {model.state}"


@pytest.mark.parametrize("path", [
    pytest.param("G karta P1 ok M anuluj G", id="T1"),
    pytest.param("G karta P1 zły P2 ok M", id="T2"),
    pytest.param("G karta P1 zły P2 zły P3 ok M", id="T3"),
    pytest.param("G karta P1 zły P2 zły P3 zły K", id="T4"),
    pytest.param("G karta P1 anuluj G", id="T5"),
    pytest.param("G karta P1 zły P2 anuluj G", id="T6"),
    pytest.param("G karta P1 zły P2 zły P3 anuluj G", id="T7"),
])
def test_valid_transitions(path):
    walk(Atm(), path)


@pytest.mark.parametrize("event", ["karta", "ok", "zły", "anuluj"])
def test_final_state_accepts_no_event(event):
    model = Atm()
    walk(model, "G karta P1 zły P2 zły P3 zły K")
    with pytest.raises(InvalidTransition):
        model.event(event)
    assert model.state == "K"


# 0-switch: every SINGLE transition looks correct – also with the defect
@pytest.mark.parametrize("reset_on_card", [True, False], ids=["correct", "defect"])
def test_0_switch_paths_do_not_reveal_the_defect(reset_on_card):
    for path in ["G karta P1 zły P2 anuluj G", "G karta P1 ok M anuluj G"]:
        walk(Atm(reset_on_card=reset_on_card), path)


# a sequence with the pair (P2 anuluj G, G karta P1) reveals the missing reset
@pytest.mark.parametrize("reset_on_card", [
    pytest.param(True, id="correct"),
    pytest.param(False, id="defect", marks=pytest.mark.xfail(
        reason="the counter is not reset for a new card – only a pair of transitions shows it")),
])
def test_pair_reveals_missing_reset(reset_on_card):
    walk(Atm(reset_on_card=reset_on_card),
         "G karta P1 zły P2 anuluj G karta P1 zły P2")
