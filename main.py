import numpy as np

# Define node structure
class Node():
    # Needed structure:
    # P1 Available Actions, P2 Available Actions,
    # P1 Chosen Action, P2 Chosen Action,
    # P1 Remaining HP, P2 Remaining HP.
    # Children
    p1_hp = 0
    p2_hp = 0
    p1_actions = []
    p2_actions = []
    p1_chose = ""
    p2_chose = ""
    children_nodes = []

def makeNode(p1hp, p2hp, p1a, p2a, p1c, p2c):
    newnode = Node()
    newnode.p1_hp = p1hp
    newnode.p2_hp = p2hp
    if(newnode.p1_hp <= 0 and newnode.p2_hp <= 0):
        return((0, 0))
    elif(newnode.p1_hp <= 0):
        return((0, newnode.p2_hp))
    elif(newnode.p2_hp <= 0):
        return((newnode.p1_hp, 0))
    else:
        newnode.p1_actions = p1a
        newnode.p2_actions = p2a
        newnode.p1_chose = p1c
        newnode.p2_chose = p2c
        
        add_children()

        return newnode

def add_children(parent, p1_action_set, p2_action_set):
    p1_damage_dealt = 0
    p2_damage_dealt = 0

    for action1 in p1_action_set:
        for action2 in p2_action_set:
            match action1:
                case "Sword" | "Lava Bucket":
                    p1_damage_dealt = 3
                case "Axe" | "Bow":
                    p1_damage_dealt = 2.5
                case "Golden Apple" | "Shield":
                    p1_damage_dealt = 0
            match action2:
                case "Sword" | "Lava Bucket":
                    p2_damage_dealt = 3
                case "Axe" | "Bow":
                    p2_damage_dealt = 2.5
                case "Golden Apple" | "Shield":
                    p2_damage_dealt = 0

    # unique interactions
    if(action1 == "Golden Apple"):
        p2_damage_dealt -= 4
        if(p1_has_shield):
            p1_action_set = Player_Actions_NoApple
        else:
            p1_action_set = Player_Actions_NoSNoA
        p1_has_apple = False
    if(action2 == "Golden Apple"):
        p1_damage_dealt -= 4
        if(p2_has_shield):
            p2_action_set = Player_Actions_NoApple
        else:
            p2_action_set = Player_Actions_NoSNoA
        p2_has_apple = False

    
                    


# A couple different sets of actions
Player_Actions_All = ["Sword", "Axe", "Lava Bucket", "Bow", "Golden Apple", "Shield"]
Player_Actions_NoShield = ["Sword", "Axe", "Lava Bucket", "Bow", "Golden Apple"]
Player_Actions_NoApple = ["Sword", "Axe", "Lava Bucket", "Bow", "Shield"]
Player_Actions_NoSNoA = ["Sword", "Axe", "Lava Bucket", "Bow"]

# Some case variables
p1_has_apple = True
p2_has_apple = False
p1_has_shield = True
p2_has_shield = False

# Each Player's personal set of actions (will be all to start)
P1_Actions = Player_Actions_All
P2_Actions = Player_Actions_All

# Make our first node
StartNode = makeNode(10, 10, P1_Actions, P2_Actions, None, None)

