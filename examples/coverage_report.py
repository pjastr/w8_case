"""Slides "Liczenie pokrycia w praktyce", "Liczenie par – drzwi", "Drzewo przejść".

    python examples/coverage_report.py
Which elements of each criterion do the test paths cover – and which are missing?
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # import from src/

from statemachine import atm                                            # noqa: E402
from statemachine.coverage import (all_pairs, coverage, pairs_of,       # noqa: E402
                                   states_of, transitions_of)
from statemachine.door import Door                                      # noqa: E402
from statemachine.tree import transition_tree                           # noqa: E402

TESTS = ["Otwarte zamknij Zamknięte zarygluj Zaryglowane",
         "Otwarte zamknij Zamknięte otwórz Otwarte"]

states = set().union(*(states_of(t) for t in TESTS))
transitions = set().union(*(transitions_of(t) for t in TESTS))
pairs = set().union(*(pairs_of(t) for t in TESTS))
every_pair = all_pairs(Door.TRANSITIONS)

print("Door – two tests from the slide")
print(f"  states:              {coverage(states, Door.STATES)}")
print(f"  transitions 0-switch {coverage(transitions, Door.TRANSITIONS)}"
      f", not covered: {Door.TRANSITIONS.keys() - transitions}")
print(f"  pairs 1-switch       {coverage(pairs, every_pair)}")
for incoming, outgoing in sorted(every_pair - pairs):
    print(f"    missing pair: {incoming[0]} –{incoming[1]}→ … –{outgoing[1]}→")

print("\nTransition tree – door")
for number, path in enumerate(transition_tree(Door.TRANSITIONS, "Otwarte"), 1):
    print(f"  path {number}: {path}")

print("\nTransition tree – ATM")
paths = transition_tree(atm.TRANSITIONS, "G")
for number, path in enumerate(paths, 1):
    print(f"  path {number}: {path}")
covered = set().union(*(transitions_of(p) for p in paths))
print(f"  0-switch: {coverage(covered, atm.TRANSITIONS)}, "
      f"pairs in the model: {len(all_pairs(atm.TRANSITIONS))}")
