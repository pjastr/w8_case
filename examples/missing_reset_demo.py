"""Slide "Przykład: brak resetu licznika".

    python examples/missing_reset_demo.py
The same event sequence on a correct ATM and on one that does not reset
the PIN counter for a new card. Every single transition looks fine –
only the sequence (a pair of transitions) shows the difference.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # import from src/

from statemachine.atm import Atm                    # noqa: E402

EVENTS = ["karta", "zły", "anuluj", "karta", "zły"]

def seen(model):
    """What the user sees (the screen) + the hidden counter in brackets."""
    return f"{model.screen}[n={model.attempts}]" if model.screen == "PIN" else model.screen


for label, model in [("correct", Atm()), ("defect ", Atm(reset_on_card=False))]:
    trace = [seen(model)]
    for event in EVENTS:
        model.event(event)
        trace.append(f"–{event}→ {seen(model)}")
    print(f"{label}: {' '.join(trace)}")
print("The screen is the same (PIN) – the difference is in the hidden counter n.")
