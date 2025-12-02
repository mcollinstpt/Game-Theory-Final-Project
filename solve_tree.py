# solve_tree.py
import numpy as np
import itertools
from node import state_key

EPS = 1e-9

def solve(root, memo, show_progress=True):
    import numpy as np
    values = {}
    strategies = {}

    def solve_node(node):
        k = state_key(node)
        if node.payoff is not None:
            values[k] = node.payoff
            return node.payoff

        # Mark in-progress
        node.payoff = (0.0, 0.0)

        if node.terminal:
            node.payoff = (float(node.p1_hp), float(node.p2_hp))
            values[k] = node.payoff
            strategies[k] = {
                'type': 'terminal',
                'p1': {a: 0.0 for a in node.p1_actions},
                'p2': {a: 0.0 for a in node.p2_actions}
            }
            return node.payoff

        # Solve children first
        child_values = {}
        for (a1, a2), child in node.children.items():
            child_values[(a1, a2)] = solve_node(child)

        # Build payoff matrices
        p1_actions = node.p1_actions
        p2_actions = node.p2_actions
        m, n = len(p1_actions), len(p2_actions)
        M1 = np.zeros((m, n))
        M2 = np.zeros((m, n))
        for i, a1 in enumerate(p1_actions):
            for j, a2 in enumerate(p2_actions):
                v1, v2 = child_values[(a1, a2)]
                M1[i, j] = v1
                M2[i, j] = v2

        # Pure backward-induction strategy
        row_p2_choice = np.argmax(M2, axis=1)
        p1_payoffs_after_p2 = [M1[i, row_p2_choice[i]] for i in range(m)]
        best_row_idx = int(np.argmax(p1_payoffs_after_p2))
        bi_p1_payoff = float(p1_payoffs_after_p2[best_row_idx])
        bi_p2_payoff = float(M2[best_row_idx, row_p2_choice[best_row_idx]])
        bi_p1_action = p1_actions[best_row_idx]
        bi_p2_action = p2_actions[row_p2_choice[best_row_idx]]

        # Store
        node.payoff = (bi_p1_payoff, bi_p2_payoff)
        values[k] = node.payoff
        strategies[k] = {
            'type': 'pure_bi',
            'p1': {a: 1.0 if a == bi_p1_action else 0.0 for a in p1_actions},
            'p2': {a: 1.0 if a == bi_p2_action else 0.0 for a in p2_actions}
        }
        return node.payoff

    solve_node(root)
    return values, strategies