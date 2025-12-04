import numpy as np
from scipy.optimize import linprog
from node import state_key

def solve(root, memo):
    values = {}
    strategies = {}

    # 1. Initialize values for all nodes with a heuristic
    # This prevents crashes if we hit a cycle that wasn't caught by loop protection,
    # though standard loop protection handles the explicit cases.
    for k, node in memo.items():
        values[k] = (float(node.p1_hp), float(node.p2_hp))

    # 2. Sort nodes for Iterative Backward Induction
    # Solving from low HP (end game) to high HP (start game) ensures
    # that when we solve a parent, the children are usually already solved.
    print("Sorting nodes for iterative solver...")
    all_nodes = list(memo.values())
    # FIX: Process "Later Game" (Used Gapples) before "Early Game" (Unused Gapples)
    # 1. Sort by number of Gapples used (Descending: 2 -> 1 -> 0)
    # 2. Then sort by HP (Ascending: 0 -> Max)
    all_nodes.sort(key=lambda n: (
        -int(n.p1_gapple_used) - int(n.p2_gapple_used), 
        n.p1_hp + n.p2_hp
    ))

    print(f"Solving {len(all_nodes)} states iteratively...")
    
    # 3. Iterate through nodes (Bottom-Up)
    for idx, node in enumerate(all_nodes):
        if idx % 5000 == 0:
            print(f"Solved {idx}/{len(all_nodes)} nodes...")
            
        k = state_key(node)
        
        # --- Handle Terminal Nodes ---
        if node.terminal:
            # If the node has a pre-set payoff (like a loop node), use it.
            # Otherwise use the current HP.
            if node.payoff is not None:
                final_payoff = node.payoff
            else:
                final_payoff = (float(node.p1_hp), float(node.p2_hp))
            
            # Store finalized values
            node.payoff = final_payoff
            values[k] = final_payoff
            strategies[k] = {
                'type': 'terminal',
                'p1': {a: 0.0 for a in node.p1_actions},
                'p2': {a: 0.0 for a in node.p2_actions},
                'value': 0.0
            }
            continue

        # --- Solve Non-Terminal Nodes (Mixed Strategy) ---
        p1_actions = node.p1_actions
        p2_actions = node.p2_actions
        m, n = len(p1_actions), len(p2_actions)
        
        # Arrays for calculation
        A = np.zeros((m, n))
        raw_p1_vals = np.zeros((m, n))
        raw_p2_vals = np.zeros((m, n))

        # Fill payoff matrix based on children
        for i, a1 in enumerate(p1_actions):
            for j, a2 in enumerate(p2_actions):
                child = node.children.get((a1, a2))
                
                v1, v2 = 0.0, 0.0
                if child:
                    child_k = state_key(child)
                    
                    # === THE GHOST LOOP FIX ===
                    # 1. Check if child has a forced payoff (Loop Node)
                    # Loop nodes are not in 'memo'/'values', so we must check the object attribute.
                    if child.payoff is not None:
                         v1, v2 = child.payoff
                    
                    # 2. Check if child is already solved (Standard Backward Induction)
                    elif child_k in values:
                         v1, v2 = values[child_k]
                    
                    # 3. Fallback: Child not processed yet (should be rare with sorted list)
                    else:
                         v1, v2 = (float(child.p1_hp), float(child.p2_hp))
                else:
                    # Fallback if logic fails and child is missing
                    v1, v2 = (float(node.p1_hp), float(node.p2_hp))

                raw_p1_vals[i, j] = v1
                raw_p2_vals[i, j] = v2
                
                # Zero-Sum Heuristic: Net Health Advantage
                # We solve for max(MyHP - EnemyHP)
                A[i, j] = v1 - v2 

        # Solve Matrix Game (LP) to find MSNE probabilities
        p, v = solve_matrix_game(A)
        q, _ = solve_matrix_game(-A.T)

        # Calculate Expected Payoff (Weighted Average of Future HP)
        # E[HP] = p^T * Matrix * q
        p_vec = p.reshape(1, m)
        q_vec = q.reshape(n, 1)
        exp_p1_hp = float(np.dot(np.dot(p_vec, raw_p1_vals), q_vec))
        exp_p2_hp = float(np.dot(np.dot(p_vec, raw_p2_vals), q_vec))

        # Update Value and Strategy
        node.payoff = (exp_p1_hp, exp_p2_hp)
        values[k] = node.payoff
        strategies[k] = {
            'type': 'mixed_nash',
            'p1': {act: p[i] for i, act in enumerate(p1_actions)},
            'p2': {act: q[i] for i, act in enumerate(p2_actions)},
            'value': v
        }

    return values, strategies

def solve_matrix_game(A):
    """
    Solves a zero-sum matrix game for the row player using Linear Programming.
    Returns: (optimal_strategy_array, game_value)
    """
    m, n = A.shape
    
    # Offset to ensure positive values for LP (Standard technique)
    offset = abs(np.min(A)) + 1.0 
    M = A + offset
    
    # Scipy Linprog Setup
    # Minimize sum(x) s.t. M^T * x >= 1
    c = np.ones(m)
    A_ub = -M.T
    b_ub = -np.ones(n)
    bounds = [(0, None) for _ in range(m)]

    # 'highs' method is robust and standard for modern scipy
    res = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=bounds, method='highs')

    if res.success:
        total_x = np.sum(res.x)
        if total_x > 0:
            value = (1.0 / total_x) - offset
            strategy = res.x / total_x
            
            # Clean up near-zero probabilities
            strategy[strategy < 1e-9] = 0.0
            if np.sum(strategy) > 0:
                strategy = strategy / np.sum(strategy)
            else:
                strategy = np.ones(m) / m
            
            return strategy, value
            
    # Fallback (Uniform random) if solver fails
    return np.ones(m) / m, 0.0