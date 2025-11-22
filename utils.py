from itertools import product
from config import ACTIONS, DAMAGE, GAPPLE_HEAL, SHIELD_COOLDOWN

def available_actions(p_gapple_used, p_shield_cd):
    acts = ["sword", "axe", "bow", "lava"]
    if not p_gapple_used:
        acts.append("gapple")
    if p_shield_cd == 0:
        acts.append("shield")
    return acts

def apply_actions(p1_hp, p2_hp, p1_gapple_used, p2_gapple_used, p1_cd, p2_cd, a1, a2):
    heal1 = GAPPLE_HEAL if a1 == "gapple" else 0.0
    heal2 = GAPPLE_HEAL if a2 == "gapple" else 0.0

    dmg_to_p1 = 0.0
    dmg_to_p2 = 0.0

    p1_shielding = (a1 == "shield")
    p2_shielding = (a2 == "shield")

    # Compute damage from P2 -> P1
    if a2 == "sword":
        dmg_to_p1 += 0.0 if p1_shielding else DAMAGE["sword"]
    elif a2 == "axe":
        dmg_to_p1 += 0.0 if p1_shielding else DAMAGE["axe"]
    elif a2 == "bow":
        dmg_to_p2 += DAMAGE["bow"] if p1_shielding else 0.0
        dmg_to_p1 += 0.0 if p1_shielding else DAMAGE["bow"]
    elif a2 == "lava":
        dmg_to_p1 += DAMAGE["lava"]

    # P1 -> P2
    if a1 == "sword":
        dmg_to_p2 += 0.0 if p2_shielding else DAMAGE["sword"]
    elif a1 == "axe":
        dmg_to_p2 += 0.0 if p2_shielding else DAMAGE["axe"]
    elif a1 == "bow":
        dmg_to_p1 += DAMAGE["bow"] if p2_shielding else 0.0
        dmg_to_p2 += 0.0 if p2_shielding else DAMAGE["bow"]
    elif a1 == "lava":
        dmg_to_p2 += DAMAGE["lava"]

    new_p1_hp = p1_hp + heal1 - dmg_to_p1
    new_p2_hp = p2_hp + heal2 - dmg_to_p2

    new_p1_gapple_used = p1_gapple_used or (a1 == "gapple")
    new_p2_gapple_used = p2_gapple_used or (a2 == "gapple")

    # Shield cooldown only triggers if hit by axe
    def next_cd(prev_cd, got_hit_by_axe):
        return SHIELD_COOLDOWN if got_hit_by_axe else max(prev_cd - 1, 0)

    p1_hit_by_axe = (a2 == "axe" and not p1_shielding)
    p2_hit_by_axe = (a1 == "axe" and not p2_shielding)

    new_p1_cd = next_cd(p1_cd, p1_hit_by_axe)
    new_p2_cd = next_cd(p2_cd, p2_hit_by_axe)

    terminal = new_p1_hp <= 0 or new_p2_hp <= 0
    if new_p1_hp <= 0 and new_p2_hp <= 0:
        terminal = True

    return (new_p1_hp, new_p2_hp, new_p1_gapple_used, new_p2_gapple_used,
            new_p1_cd, new_p2_cd, terminal, (dmg_to_p1, dmg_to_p2))

def causes_infinite_cycle(prev_actions, curr_actions):
    if prev_actions is None:
        return False
    pa1, pa2 = prev_actions
    ca1, ca2 = curr_actions
    # shield-shield loop
    if pa1 == "shield" and pa2 == "shield" and ca1 == "shield" and ca2 == "shield":
        return True
    # sword-shield cycle
    if ((pa1 == "shield" and pa2 == "sword") or (pa1 == "sword" and pa2 == "shield")):
        if ((ca1 == "shield" and ca2 == "sword") or (ca1 == "sword" and ca2 == "shield")):
            return True
    return False
