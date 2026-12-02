"""Slides "Kryteria pokrycia", "Liczenie par – drzwi", "Liczenie pokrycia w praktyce",
"Drzewo przejść" – coverage counted by code, no browser."""
from statemachine import atm
from statemachine.coverage import (all_pairs, coverage, pairs_of,
                                   states_of, transitions_of)
from statemachine.door import Door
from statemachine.tree import transition_tree

TESTS = ["Otwarte zamknij Zamknięte zarygluj Zaryglowane",
         "Otwarte zamknij Zamknięte otwórz Otwarte"]
ONE_LONG_TEST = ("Otwarte zamknij Zamknięte zarygluj Zaryglowane "
                 "odrygluj Zamknięte otwórz Otwarte")


def test_all_states_coverage():
    assert coverage(states_of(TESTS[0]), Door.STATES) == "3/3"


def test_valid_transitions_coverage_from_the_slide():
    covered = set().union(*(transitions_of(t) for t in TESTS))
    assert coverage(covered, Door.TRANSITIONS) == "3/4"
    assert Door.TRANSITIONS.keys() - covered == {("Zaryglowane", "odrygluj")}


def test_one_test_covers_all_valid_transitions():
    assert coverage(transitions_of(ONE_LONG_TEST), Door.TRANSITIONS) == "4/4"


def test_door_has_6_pairs():
    # Σ over states: incoming × outgoing = 1×1 + 2×2 + 1×1
    assert len(all_pairs(Door.TRANSITIONS)) == 6


def test_one_sequence_covers_all_pairs():
    sequence = ("Otwarte zamknij Zamknięte otwórz Otwarte zamknij Zamknięte "
                "zarygluj Zaryglowane odrygluj Zamknięte zarygluj Zaryglowane "
                "odrygluj Zamknięte otwórz Otwarte")
    assert coverage(pairs_of(sequence), all_pairs(Door.TRANSITIONS)) == "6/6"


def test_0_switch_does_not_imply_1_switch():
    # 100% of transitions, but only some of the pairs
    assert coverage(pairs_of(ONE_LONG_TEST), all_pairs(Door.TRANSITIONS)) == "3/6"


def test_transition_tree_door():
    assert transition_tree(Door.TRANSITIONS, "Otwarte") == [
        "Otwarte zamknij Zamknięte otwórz Otwarte",
        "Otwarte zamknij Zamknięte zarygluj Zaryglowane odrygluj Zamknięte",
    ]


def test_transition_tree_covers_all_valid_transitions_of_the_atm():
    paths = transition_tree(atm.TRANSITIONS, "G")
    covered = set().union(*(transitions_of(p) for p in paths))
    assert coverage(covered, atm.TRANSITIONS) == "11/11"


def test_atm_state_table():
    cells = len(atm.STATES) * len(atm.EVENTS)
    assert (cells, len(atm.TRANSITIONS), cells - len(atm.TRANSITIONS)) == (24, 11, 13)
