import time
from node import Node, make_node, state_key
from config import START_HP
import solve_tree

def main():
    root = Node(
        p1_hp=START_HP,
        p2_hp=START_HP,
        p1_gapple_used=False,
        p2_gapple_used=False,
        p1_lava_used=False,
        p2_lava_used=False,
        p1_shield_cd=0,
        p2_shield_cd=0,
        prev_actions=[None, None],
        p1_actions=["sword", "axe", "bow", "gapple", "lava", "shield"],
        p2_actions=["sword", "axe", "bow", "gapple", "lava", "shield"],
        terminal=False
    )

    memo = {state_key(root): root}

    print("Building game tree...")
    start_time = time.time()

    # Track progress safely
    progress_interval = 50000
    last_print = 0

    def build(node):
        nonlocal last_print

        # progress printing
        size = len(memo)
        if size - last_print >= progress_interval:
            last_print = size
            print(f"States: {size:,}")

        # actual logic call
        make_node(node, memo)

    # Start building
    build(root)

    # Done
    elapsed = time.time() - start_time
    print(f"\nFinished building tree.")
    print(f"Total states: {len(memo):,}")
    print(f"Time: {elapsed:.2f}s")

    values, strategies = solve_tree.solve(root, memo, show_progress=True)

    print_equilibrium_path(root, strategies, memo)

    verify_backward_induction(root, strategies, memo, max_steps=5)

def print_equilibrium_path(root, strategies, key2node):
    """
    Walk the tree from root to a terminal node following the backward induction strategy.
    """
    node = root
    step = 0
    while not node.terminal:
        k = state_key(node)
        if k not in strategies:
            print(f"Missing strategy for node at step {step}. Stopping.")
            break
        strat = strategies[k]

        # Pick P1 and P2 actions: choose the highest-probability action
        if strat['type'] in ('pure_bi', 'mixed'):
            a1 = max(strat['p1'], key=lambda x: strat['p1'][x])
            a2 = max(strat['p2'], key=lambda x: strat['p2'][x])
        else:  # terminal
            break

        print(f"Step {step}: P1 -> {a1}, P2 -> {a2}, HP: ({node.p1_hp}, {node.p2_hp})")

        # Move to child
        child = node.children.get((a1, a2))
        if child is None:
            print(f"No child node for actions ({a1}, {a2}). Stopping.")
            break
        node = child
        step += 1

    print(f"End of path at step {step}. Terminal HP: ({node.p1_hp}, {node.p2_hp})")

def verify_backward_induction(node, strategies, key2node, max_steps=5):
    """
    Walks down the tree following the BI / mixed strategy.
    At each node, prints:
      - all P1 actions grouped with best P2 response payoffs
      - the chosen action according to strategies
      - the expected / stored payoff
    Stops after max_steps for brevity.
    """
    import numpy as np

    current = node
    step = 0
    while not current.terminal and step < max_steps:
        k = state_key(current)
        if k not in strategies:
            print(f"Step {step}: No strategy found. Stopping.")
            break

        strat = strategies[k]
        p1_actions = current.p1_actions
        p2_actions = current.p2_actions

        # Build payoff matrices from child nodes
        M1 = np.zeros((len(p1_actions), len(p2_actions)))
        M2 = np.zeros_like(M1)
        for i, a1 in enumerate(p1_actions):
            for j, a2 in enumerate(p2_actions):
                child = current.children.get((a1, a2))
                if child:
                    payoff = child.payoff if child.payoff else (child.p1_hp, child.p2_hp)
                    M1[i,j] = payoff[0]
                    M2[i,j] = payoff[1]
                else:
                    M1[i,j] = M2[i,j] = -1  # loop-protected nodes

        # Step 1: For each P1 action, find best P2 response
        row_p2_choice = np.argmax(M2, axis=1)
        p1_payoffs_after_p2 = [M1[i,row_p2_choice[i]] for i in range(len(p1_actions))]

        print(f"\nStep {step} | Node HP: ({current.p1_hp}, {current.p2_hp})")
        print("P1 action grouping with best P2 response:")
        for i, a1 in enumerate(p1_actions):
            a2_best = p2_actions[row_p2_choice[i]]
            payoff = p1_payoffs_after_p2[i], M2[i,row_p2_choice[i]]
            print(f"  P1 -> {a1}, Best P2 -> {a2_best}, Payoffs -> {payoff}")

        # Step 2: Verify BI / mixed strategy choice
        if strat['type'] in ('pure_bi', 'mixed'):
            chosen_a1 = max(strat['p1'], key=lambda x: strat['p1'][x])
            chosen_a2 = max(strat['p2'], key=lambda x: strat['p2'][x])
            expected = node.payoff
            print(f"Chosen by strategy: P1 -> {chosen_a1}, P2 -> {chosen_a2}, Expected payoff: {expected}")
        else:
            print("Terminal node.")

        # Move to child
        child = current.children.get((chosen_a1, chosen_a2))
        if child is None:
            print("No child found. Stopping.")
            break

        current = child
        step += 1

if __name__ == "__main__":
    main()