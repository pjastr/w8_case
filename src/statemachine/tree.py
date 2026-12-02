"""Transition tree: test paths that cover all valid transitions (0-switch).

Slide "Drzewo przejść":
1. the root is the initial state,
2. every transition leaving a state is a branch,
3. a state that ALREADY appeared in the tree is a leaf (not expanded again),
4. a final state (no outgoing transitions) is a leaf,
5. every root-to-leaf path is one test case.
"""


def transition_tree(transitions: dict, initial: str) -> list[str]:
    """Paths "S1 e1 S2 e2 …" from the root to every leaf (depth first)."""
    paths: list[str] = []
    expanded: set[str] = set()          # states already in the tree (rule 3)

    def grow(path: list[str]) -> None:
        state = path[-1]
        outgoing = [(event, target) for (source, event), target
                    in transitions.items() if source == state]
        if state in expanded or not outgoing:      # rules 3 and 4: a leaf
            paths.append(" ".join(path))
            return
        expanded.add(state)
        for event, target in outgoing:             # rule 2: one branch per transition
            grow(path + [event, target])

    grow([initial])
    return paths
