from config import START_HP
from solver import solve_state_iterative
from print_utils import summarize_node
from export_utils import export_tree_to_json, export_tree_to_csv

root = solve_state_iterative(START_HP, START_HP, False, False, 0, 0, None, None, debug=True)

print("Root summary:")
print(summarize_node(root))
print("\nAll NE at root (if any):", root.get("nes"))
print("Selected action (used for propagation):", root.get("action"))
print("Selected payoff:", root.get("payoff"))
print("\nMemoized solved states count:", solve_state_iterative.cache_info().currsize)

# Export to JSON
export_tree_to_json(root, "minecraft_pvp_tree.json")

# Export to CSV
export_tree_to_csv(root, "minecraft_pvp_tree.csv")
