"""Lecture example: a door – 3 states, 4 events, 4 valid transitions.

The model (specification) is data: (state, event) -> target state.
A pair that is not in TRANSITIONS is an invalid transition.
"""


class InvalidTransition(Exception):
    """The event is not allowed in the current state."""


class Door:
    STATES = ["Otwarte", "Zamknięte", "Zaryglowane"]
    EVENTS = ["zamknij", "otwórz", "zarygluj", "odrygluj"]
    INITIAL = "Otwarte"
    TRANSITIONS = {
        ("Otwarte", "zamknij"): "Zamknięte",
        ("Zamknięte", "otwórz"): "Otwarte",
        ("Zamknięte", "zarygluj"): "Zaryglowane",
        ("Zaryglowane", "odrygluj"): "Zamknięte",
    }

    def __init__(self):
        self.state = self.INITIAL

    def event(self, name: str) -> None:
        key = (self.state, name)
        if key not in self.TRANSITIONS:
            raise InvalidTransition(f"{self.state} → {name}")
        self.state = self.TRANSITIONS[key]
