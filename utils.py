from config import ACTIONS, GAPPLE_HEAL, SHIELD_COOLDOWN

def available_actions(gapple_used, lava_used, shield_cd):
    acts = ["sword", "axe", "bow"]
    if not gapple_used:
        acts.append("gapple")
    if not lava_used:
        acts.append("lava")
    if shield_cd == 0:
        acts.append("shield")
    return acts

