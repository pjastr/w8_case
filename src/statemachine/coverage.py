"""Coverage of a state machine by test paths written as "S1 e1 S2 e2 S3 …".

Slides "Liczenie pokrycia w praktyce", "Pary przejść (1-switch)", "Liczenie par – drzwi".
"""


def steps(path: str) -> list[tuple[str, str, str]]:
    """'O e1 Z e2 R' -> [('O', 'e1', 'Z'), ('Z', 'e2', 'R')]."""
    k = path.split()
    return [(k[i - 1], k[i], k[i + 1]) for i in range(1, len(k), 2)]


def states_of(path: str) -> set[str]:
    return set(path.split()[0::2])                      # every second word: states


def transitions_of(path: str) -> set[tuple[str, str]]:
    """{(state, event), …} – the elements of 0-switch coverage."""
    k = path.split()
    return {(k[i - 1], k[i]) for i in range(1, len(k), 2)}


def pairs_of(path: str) -> set[tuple[tuple[str, str], tuple[str, str]]]:
    """Pairs of consecutive transitions – the elements of 1-switch coverage."""
    t = [(source, event) for source, event, _ in steps(path)]
    return set(zip(t, t[1:]))                           # (1st, 2nd), (2nd, 3rd), …


def all_pairs(transitions: dict) -> set:
    """Every pair (incoming, outgoing) through every state of the model."""
    return {(incoming, outgoing)
            for incoming, target in transitions.items()
            for outgoing in transitions if outgoing[0] == target}


def coverage(covered: set, all_items) -> str:
    """'3/4' – covered elements / all elements."""
    all_items = set(all_items)
    return f"{len(covered & all_items)}/{len(all_items)}"
