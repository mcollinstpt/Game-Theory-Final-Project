from config import ACTIONS

class Node:
    def __init__(self, p1_hp, p2_hp, p1_gapple_used=False, p2_gapple_used=False,
                 p1_lava_used=False, p2_lava_used=False, p1_shield_cd=0, p2_shield_cd=0, prev_actions=None,
                 p1_actions = None, p2_actions = None, payoff = None, terminal = False, parent=None):
        self.p1_hp = p1_hp
        self.p2_hp = p2_hp
        self.p1_gapple_used = p1_gapple_used
        self.p2_gapple_used = p2_gapple_used
        self.p1_lava_used = p1_lava_used
        self.p2_lava_used = p2_lava_used
        self.p1_shield_cd = p1_shield_cd
        self.p2_shield_cd = p2_shield_cd
        self.prev_actions = prev_actions or [None, None]
        self.p1_actions = list(p1_actions) if p1_actions else []
        self.p2_actions = list(p2_actions) if p2_actions else []
        self.terminal = terminal
        self.children = {}
        self.payoff = payoff
        self.parent = parent

def make_node(parent, memo):
    for action1 in parent.p1_actions:
        for action2 in parent.p2_actions:

            # Compute transition
            result = apply_actions(
                parent.p1_hp, parent.p2_hp,
                parent.p1_gapple_used, parent.p2_gapple_used,
                parent.p1_lava_used, parent.p2_lava_used,
                parent.p1_shield_cd, parent.p2_shield_cd,
                action1, action2,
                parent.prev_actions[0], parent.prev_actions[1]
            )

            # unpack result
            # apply_actions returns 11 items normally, or 12 items (including loop_payoff)
            if len(result) == 12:
                (new_p1_hp, new_p2_hp,
                 new_p1_gap, new_p2_gap,
                 new_p1_lava, new_p2_lava,
                 new_p1_shcd, new_p2_shcd,
                 p1_actions, p2_actions,
                 terminal, loop_payoff) = result
            else:
                (new_p1_hp, new_p2_hp,
                 new_p1_gap, new_p2_gap,
                 new_p1_lava, new_p2_lava,
                 new_p1_shcd, new_p2_shcd,
                 p1_actions, p2_actions,
                 terminal) = result
                loop_payoff = None
                
            # --- START FIX FOR LOOP PROTECTION ISSUE ---
            
            # If a loop-ending condition was met (e.g., repeating shield/shield), 
            # we MUST create a terminal node with the penalty payoff,
            # even if the state key (HP/CD) is the same as an existing node.
            if loop_payoff is not None:
                child = Node(
                    new_p1_hp, new_p2_hp,
                    new_p1_gap, new_p2_gap,
                    new_p1_lava, new_p2_lava,
                    new_p1_shcd, new_p2_shcd,
                    [action1, action2],
                    p1_actions, p2_actions,
                    terminal=True,
                    parent=parent,
                    payoff=loop_payoff  # Should be (-1, -1)
                )
            else:
                # Normal state: compute key for memoization
                temp = Node(
                    new_p1_hp, new_p2_hp,
                    new_p1_gap, new_p2_gap,
                    new_p1_lava, new_p2_lava,
                    new_p1_shcd, new_p2_shcd,
                    [action1, action2],
                    p1_actions, p2_actions,
                    terminal=terminal
                )
                key = state_key(temp)

                # If new state, create a real node
                if key not in memo:
                    child = Node(
                        new_p1_hp, new_p2_hp,
                        new_p1_gap, new_p2_gap,
                        new_p1_lava, new_p2_lava,
                        new_p1_shcd, new_p2_shcd,
                        [action1, action2],
                        p1_actions, p2_actions,
                        terminal=terminal,
                        parent=parent,
                        payoff=None # Normal states have payoff=None until solved
                    )
                    memo[key] = child

                    if not terminal:
                        make_node(child, memo)
                else:
                    # State already exists, reuse it (creating a cycle if not terminal)
                    child = memo[key]
            
            # Link child
            parent.children[(action1, action2)] = child

def apply_actions(p1_hp, p2_hp, p1_gapple_used, p2_gapple_used, p1_lava_used, p2_lava_used,
                  p1_shield_cd, p2_shield_cd, a1, a2, prev_action_1, prev_action_2):
    new_p1_hp = p1_hp
    new_p2_hp = p2_hp
    new_p1_gap = p1_gapple_used
    new_p2_gap = p2_gapple_used
    new_p1_lava = p1_lava_used
    new_p2_lava = p2_lava_used
    
    # Shield CD updates BEFORE action
    new_p1_shcd = max(0, p1_shield_cd - 1)
    new_p2_shcd = max(0, p2_shield_cd - 1)

    p1_dmg_out = 0.0
    p2_dmg_out = 0.0
    p1_heal = 0.0
    p2_heal = 0.0

    match a1:
        case "sword":
            if(a2 != "shield"):
                p1_dmg_out = 3.0
        case "axe":
            if(a2 != "shield"):
                p1_dmg_out = 2.5
            else:
                new_p2_shcd = 3 # P2 shield broken, 3 turn cooldown
        case "bow":
            if(a2 != "shield"):
                p1_dmg_out = 2.5
            else:
                p2_dmg_out = 2.5 # P2 shield reflects, P2 deals damage
        case "lava":
            p1_dmg_out = 3.0
            new_p1_lava = True
        case "gapple":
            p1_heal = 4.0
            new_p1_gap = True
        case "shield":
            pass

    match a2:
        case "sword":
            if(a1 != "shield"):
                p2_dmg_out = 3.0
        case "axe":
            if(a1 != "shield"):
                p2_dmg_out = 2.5
            else:
                new_p1_shcd = 3 # P1 shield broken, 3 turn cooldown
        case "bow":
            if(a1 != "shield"):
                p2_dmg_out = 2.5
            else:
                p1_dmg_out = 2.5 # P1 shield reflects, P1 deals damage
        case "lava":
            p2_dmg_out = 3.0
            new_p2_lava = True
        case "gapple":
            p2_heal = 4.0
            new_p2_gap = True
        case "shield":
            pass


    terminal = False
    new_p1_hp = max(0, p1_hp + p1_heal - p2_dmg_out)
    new_p2_hp = max(0, p2_hp + p2_heal - p1_dmg_out)
    if(new_p1_hp == 0 or new_p2_hp == 0):
        terminal = True

    # Loop protection - Check for repeating shield cycles
    loop_payoff = None
    
    # Repeating Shield/Shield
    if (((a1 == "shield" and a2 == "shield") and (prev_action_1 == "shield" and prev_action_2 == "shield"))
        or (((a1 == "shield" and a2 == "sword") or (a1 == "sword" and a2 == "shield"))
        and ((prev_action_1 == "shield" and prev_action_2 == "sword") or (prev_action_1 == "shield" and prev_action_2 == "sword")))):
        
        terminal = True
        if new_p1_hp < new_p2_hp:
            # P1 is losing and stalling. Give P1 a massive penalty.
            # Gap becomes: -100 - 10 = -110 (Worse than losing normally)
            loop_payoff = (-100.0, float(new_p2_hp))
            
        elif new_p2_hp < new_p1_hp:
                # P2 is losing and stalling. Give P2 a massive penalty.
                # Gap becomes: 10 - (-100) = +110 (Worse for P2)
                loop_payoff = (float(new_p1_hp), -100.0)
                
        else:
                # HP is equal. Both players suffer for making the game boring.
                loop_payoff = (-1.0, -1.0)

    p1_actions = available_actions(new_p1_gap, new_p1_lava, new_p1_shcd)
    p2_actions = available_actions(new_p2_gap, new_p2_lava, new_p2_shcd)

    # If it was a loop, return the special loop payoff and dummy final state info
    if loop_payoff is not None:
        # In this loop-terminal state, we set HP to 0/0 (arbitrary for terminal) 
        # but the solver uses the loop_payoff
        return 0.0, 0.0, True, True, True, True, 0, 0, [], [], True, loop_payoff
    else:
        # Normal return
        return new_p1_hp, new_p2_hp, new_p1_gap, new_p2_gap, new_p1_lava, new_p2_lava, new_p1_shcd, new_p2_shcd, p1_actions, p2_actions, terminal

def available_actions(gapple_used, lava_used, shield_cd):
    acts = ["sword", "axe", "bow"]
    if not gapple_used:
        acts.append("gapple")
    if not lava_used:
        acts.append("lava")
    # Only allow shield if cooldown is zero
    if shield_cd == 0:
        acts.append("shield")
    return acts

def state_key(node):
    # Includes rounding to handle half-damage states correctly
    # ADDED: prev_actions to distinguish nodes based on immediate history
    return (
        round(node.p1_hp * 2),
        round(node.p2_hp * 2),
        node.p1_gapple_used,
        node.p2_gapple_used,
        node.p1_lava_used,
        node.p2_lava_used,
        node.p1_shield_cd,
        node.p2_shield_cd,
        # The Fix: Add previous actions to the key
        tuple(node.prev_actions) 
    )