import json
import csv

def export_tree_to_json(node, filename="tree.json"):
    with open(filename, "w") as f:
        json.dump(node, f, indent=2)
    print(f"Tree exported to {filename}")

def flatten_tree(node, parent_action=None, rows=None):
    """
    Flatten the tree for CSV export.
    Each row: parent_action, current node action, p1_payoff, p2_payoff, NE, note, terminal
    """
    if rows is None:
        rows = []

    row = {
        "parent_action": parent_action,
        "selected_action": node.get("action"),
        "p1_payoff": node["payoff"][0],
        "p2_payoff": node["payoff"][1],
        "NE_actions": node.get("nes"),
        "note": node.get("note", ""),
        "terminal": node.get("terminal", False)
    }
    rows.append(row)

    for action_pair, child in node.get("children", {}).items():
        flatten_tree(child, parent_action=action_pair, rows=rows)

    return rows

def export_tree_to_csv(node, filename="tree.csv"):
    rows = flatten_tree(node)
    if not rows:
        print("No rows to export")
        return
    with open(filename, "w", newline='') as csvfile:
        fieldnames = ["parent_action", "selected_action", "p1_payoff", "p2_payoff", "NE_actions", "note", "terminal"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)
    print(f"Tree exported to {filename}")
