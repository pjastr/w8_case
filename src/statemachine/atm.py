"""Lecture example: an ATM (requirements B-1 … B-4).

States: G ready, P1/P2/P3 waiting for the 1st/2nd/3rd PIN, M menu,
K card retained (final). The "unfolded" model: one state per counter value.
"""
from statemachine.door import InvalidTransition

TRANSITIONS = {
    ("G", "karta"): "P1",
    ("P1", "ok"): "M", ("P1", "zły"): "P2", ("P1", "anuluj"): "G",
    ("P2", "ok"): "M", ("P2", "zły"): "P3", ("P2", "anuluj"): "G",
    ("P3", "ok"): "M", ("P3", "zły"): "K", ("P3", "anuluj"): "G",
    ("M", "anuluj"): "G",
}
STATES = ["G", "P1", "P2", "P3", "M", "K"]
EVENTS = ["karta", "ok", "zły", "anuluj"]


class Atm:
    """The same ATM written with a counter and a guard: zły [attempts < 2] / attempts++.

    The state the user sees (asking for PIN) does not show the counter –
    a hidden state. reset_on_card=False reproduces the defect from the slide
    "Przykład: brak resetu licznika".
    """

    def __init__(self, reset_on_card: bool = True):
        self.screen = "G"          # G, PIN, M, K
        self.attempts = 0          # failed PINs for the current card
        self.reset_on_card = reset_on_card

    @property
    def state(self) -> str:
        """The state of the unfolded model: P1/P2/P3 = PIN screen + counter."""
        return f"P{self.attempts + 1}" if self.screen == "PIN" else self.screen

    def event(self, name: str) -> None:
        if (self.state, name) not in TRANSITIONS:
            raise InvalidTransition(f"{self.state} → {name}")
        if name == "karta":
            self.screen = "PIN"
            if self.reset_on_card:
                self.attempts = 0                   # the action of the transition
        elif name == "ok":
            self.screen = "M"
        elif name == "anuluj":
            self.screen = "G"
        elif name == "zły":
            if self.attempts < 2:                   # guard [attempts < 2]
                self.attempts += 1
            else:                                   # [attempts = 2] / retain card
                self.screen = "K"
