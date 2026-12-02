"""Slides "Tablica stanów", "Bankomat – tablica stanów", "Zamówienie w SklepTO".

    python examples/state_tables.py
The same model (a dictionary) printed as a state table: rows = states,
columns = events, cell = target state, "—" = invalid transition.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # import from src/

from statemachine import atm                       # noqa: E402
from statemachine.door import Door                 # noqa: E402
from webtests import orders                        # noqa: E402  (no browser is started)


def print_table(title, states, events, transitions):
    width = max(len(x) for x in [*states, *events, *transitions.values()]) + 2
    print(f"\n{title}")
    print("".ljust(width) + "".join(e.ljust(width) for e in events))
    for state in states:
        cells = [transitions.get((state, e), "—") for e in events]
        print(state.ljust(width) + "".join(c.ljust(width) for c in cells))
    total = len(states) * len(events)
    print(f"cells: {total}, valid: {len(transitions)}, invalid: {total - len(transitions)}")


print_table("Door", Door.STATES, Door.EVENTS, Door.TRANSITIONS)
print_table("ATM", atm.STATES, atm.EVENTS, atm.TRANSITIONS)
print_table("SklepTO order", orders.STATES, orders.ACTIONS, orders.TRANSITIONS)
