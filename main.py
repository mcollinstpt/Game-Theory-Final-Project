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
        size = len(memo)
        if size - last_print >= progress_interval:
            last_print = size
            print(f"States: {size:,}")
        make_node(node, memo)

    # Start building
    build(root)

    # Done
    elapsed = time.time() - start_time
    print(f"\nFinished building tree.")
    print(f"Total states: {len(memo):,}")
    print(f"Time: {elapsed:.2f}s")

    # Call the new solver function
    print("\nSolving for Mixed Strategy Nash Equilibrium...")
    values, strategies = solve_tree.solve(root, memo)

    print("\n=== EQUILIBRIUM PATH (Highest Probability Actions) ===")
    print_equilibrium_path(root, strategies, memo)

    print("\n=== MATHEMATICAL EXPECTATION ===")
    root_val = values[state_key(root)]
    print(f"Expected HP Outcome: P1 {root_val[0]:.2f} vs P2 {root_val[1]:.2f}")
    
    diff = root_val[0] - root_val[1]
    if abs(diff) < 0.1:
        print(">> Verdict: The game is Perfectly Balanced.")
    elif diff > 0:
        print(f">> Verdict: Player 1 has the advantage (by {diff:.2f} HP).")
    else:
        print(f">> Verdict: Player 2 has the advantage (by {-diff:.2f} HP).")

def print_equilibrium_path(root, strategies, key2node):
    """
    Walk the tree from root to a terminal node.
    At each step, prints the mixed strategy probabilities and follows the highest probability action.
    """
    node = root
    step = 0
    
    while not node.terminal:
        k = state_key(node)
        if k not in strategies:
            print(f"Missing strategy for node at step {step}. Stopping.")
            break
            
        strat = strategies[k]

        # Check for our new strategy type 'mixed_nash'
        if strat['type'] == 'mixed_nash':
            
            # Print the current state
            print(f"\n--- Step {step} | HP: {node.p1_hp} vs {node.p2_hp} ---")
            
            # 1. Show the probabilities calculated by the solver
            print("Player 1 Strategy:")
            p1_probs = strat['p1']
            sorted_p1 = sorted(p1_probs.items(), key=lambda x: x[1], reverse=True)
            for action, prob in sorted_p1:
                if prob > 0.01: # Only print relevant actions (>1%)
                    print(f"  {action}: {prob*100:.1f}%")

            print("Player 2 Strategy:")
            p2_probs = strat['p2']
            sorted_p2 = sorted(p2_probs.items(), key=lambda x: x[1], reverse=True)
            for action, prob in sorted_p2:
                if prob > 0.01:
                    print(f"  {action}: {prob*100:.1f}%")

            # 2. Choose the action with the highest probability for the "path"
            a1 = sorted_p1[0][0]
            a2 = sorted_p2[0][0]
            
            print(f">> Outcome: P1 chose {a1}, P2 chose {a2}")

            # Move to child
            child = node.children.get((a1, a2))
            if child is None:
                print(f"No child node for actions ({a1}, {a2}). Stopping.")
                break
            node = child
            step += 1
            
        elif strat['type'] == 'terminal':
            break
        else:
            print(f"Unknown strategy type: {strat['type']}")
            break

    print(f"\nGame Over at step {step}. Final HP: ({node.p1_hp}, {node.p2_hp})")
    if node.p1_hp > node.p2_hp:
        print("Winner: Player 1")
    elif node.p2_hp > node.p1_hp:
        print("Winner: Player 2")
    else:
        print("Draw")

if __name__ == "__main__":
    main()