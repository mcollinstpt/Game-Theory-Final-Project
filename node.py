class Node:
    def __init__(self, p1_hp, p2_hp, p1_gapple_used=False, p2_gapple_used=False,
                 p1_shield_cd=0, p2_shield_cd=0, prev_actions=None):
        self.p1_hp = p1_hp
        self.p2_hp = p2_hp
        self.p1_gapple_used = p1_gapple_used
        self.p2_gapple_used = p2_gapple_used
        #Rounds remaining until shield is usable
        self.p1_shield_cd = p1_shield_cd
        self.p2_shield_cd = p2_shield_cd
        # tuple of last actions, used to detect our infinite loops
        self.prev_actions = prev_actions
        # {(p1_action, p2_action): Node, ...}
        self.children = {}
        # (p1 payoff, p2 payoff), computed during backward induction
        self.payoff = None
