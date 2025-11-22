def summarize_node(node):
    if node["terminal"]:
        return f"Terminal: payoff={node['payoff']}"
    s = f"Payoff={node['payoff']}, NE_actions={node['nes']}, selected={node.get('action')}, note={node.get('note','')}\n"
    child_info = []
    for k,ch in list(node["children"].items())[:8]:
        if isinstance(ch, dict) and ch.get("terminal"):
            child_info.append((k, "T", ch.get("payoff")))
        else:
            child_info.append((k, "N", ch["payoff"] if "payoff" in ch else None))
    s += "Children sample: " + ", ".join(str(x) for x in child_info)
    return s
