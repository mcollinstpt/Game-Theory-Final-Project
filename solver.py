from itertools import product
from utils import available_actions, apply_actions, causes_infinite_cycle
from config import START_HP

def pure_nash_equilibria(p1_actions, p2_actions, payoff_matrix):
    """Compute pure NE given payoff matrix"""
    ne_list = []
    for a1 in p1_actions:
        for a2 in p2_actions:
            p1_pay, p2_pay = payoff_matrix[(a1, a2)]
            best_for_p1 = all(payoff_matrix[(other_a1, a2)][0] <= p1_pay + 1e-9 for other_a1 in p1_actions)
            best_for_p2 = all(payoff_matrix[(a1, other_a2)][1] <= p2_pay + 1e-9 for other_a2 in p2_actions)
            if best_for_p1 and best_for_p2:
                ne_list.append((a1, a2))
    return ne_list


def solve_state_iterative(p1_hp, p2_hp, p1_gapple_used, p2_gapple_used, p1_cd, p2_cd, prev_a1=None, prev_a2=None, debug=False):
    """Iterative DFS solver for Minecraft PVP game"""
    memo = {}

    stack = [(p1_hp, p2_hp, p1_gapple_used, p2_gapple_used, p1_cd, p2_cd, prev_a1, prev_a2)]
    resolved = {}

    # Progress tracking
    processed_states = 0

    while stack:
        state = stack[-1]
        key = (state[0], state[1], state[2], state[3], state[4], state[5], state[6], state[7])
        
        if key in resolved:
            stack.pop()
            continue

        # Check if already in memo
        if key in memo:
            resolved[key] = memo[key]
            stack.pop()
            continue

        processed_states += 1
        if debug and processed_states % 10000 == 0:
            print(f"[DEBUG] Processed {processed_states} states; stack size: {len(stack)}")

        # Terminal conditions
        p1_hp_s, p2_hp_s = state[0], state[1]
        if p1_hp_s <= 0 and p2_hp_s <= 0:
            node = {"terminal": True, "payoff": (0.0, 0.0), "nes": [], "action": None, "children": {}}
            resolved[key] = node
            memo[key] = node
            stack.pop()
            continue
        elif p1_hp_s <= 0:
            node = {"terminal": True, "payoff": (0.0, max(0.0, p2_hp_s)), "nes": [], "action": None, "children": {}}
            resolved[key] = node
            memo[key] = node
            stack.pop()
            continue
        elif p2_hp_s <= 0:
            node = {"terminal": True, "payoff": (max(0.0, p1_hp_s), 0.0), "nes": [], "action": None, "children": {}}
            resolved[key] = node
            memo[key] = node
            stack.pop()
            continue

        # Get available actions
        p1_actions = available_actions(state[2], state[4])
        p2_actions = available_actions(state[3], state[5])
        children = {}
        all_children_resolved = True

        # Generate all children
        for a1, a2 in product(p1_actions, p2_actions):
            child_key = (a1, a2)
            # Infinite loop pruning
            prev_actions = (state[6], state[7]) if state[6] is not None else None
            if causes_infinite_cycle(prev_actions, (a1, a2)):
                children[(a1, a2)] = {"terminal": True, "payoff": (-1.0, -1.0), "pruned": True}
                continue

            new_p1_hp, new_p2_hp, new_p1_gapple_used, new_p2_gapple_used, new_p1_cd, new_p2_cd, terminal, dmg = apply_actions(
                state[0], state[1], state[2], state[3], state[4], state[5], a1, a2
            )

            child_state_key = (new_p1_hp, new_p2_hp, new_p1_gapple_used, new_p2_gapple_used, new_p1_cd, new_p2_cd, a1, a2)
            if child_state_key not in resolved:
                stack.append((new_p1_hp, new_p2_hp, new_p1_gapple_used, new_p2_gapple_used, new_p1_cd, new_p2_cd, a1, a2))
                all_children_resolved = False

            children[(a1, a2)] = child_state_key

        if not all_children_resolved:
            continue  # Wait until children are resolved

        # All children resolved → compute payoffs and NE
        payoff_matrix = {}
        for a1, a2 in children:
            child_key_or_dict = children[(a1, a2)]
            if isinstance(child_key_or_dict, dict) and child_key_or_dict.get("terminal"):
                payoff_matrix[(a1, a2)] = child_key_or_dict["payoff"]
                children[(a1, a2)] = child_key_or_dict
            else:
                payoff_matrix[(a1, a2)] = resolved[child_key_or_dict]["payoff"]
                children[(a1, a2)] = resolved[child_key_or_dict]

        nes = pure_nash_equilibria(p1_actions, p2_actions, payoff_matrix)

        # Select a representative action for propagation
        if len(nes) == 0:
            best_pair = max(payoff_matrix.keys(), key=lambda k: payoff_matrix[k][0] + payoff_matrix[k][1])
            selected_payoff = payoff_matrix[best_pair]
            selected_action = best_pair
            note = "mixed_needed"
        elif len(nes) == 1:
            selected_action = nes[0]
            selected_payoff = payoff_matrix[selected_action]
            note = ""
        else:
            best = max(nes, key=lambda pair: payoff_matrix[pair][0])
            selected_action = best
            selected_payoff = payoff_matrix[best]
            note = "multiple_pure_tiebreak_p1"

        node = {
            "terminal": False,
            "payoff": selected_payoff,
            "nes": nes,
            "action": selected_action,
            "children": children,
            "note": note
        }

        resolved[key] = node
        memo[key] = node
        stack.pop()

    # Return root node
    root_key = (p1_hp, p2_hp, p1_gapple_used, p2_gapple_used, p1_cd, p2_cd, prev_a1, prev_a2)
    return resolved[root_key]
