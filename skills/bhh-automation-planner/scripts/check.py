from collections import deque

def validate(d):
    if not isinstance(d, dict):
        return ["object_required"]
    budget, rows = d.get("budget"), d.get("steps")
    if type(budget) is not int or budget < 0 or not isinstance(d.get("currency"), str) or not d["currency"].strip():
        return ["invalid_budget"]
    if not isinstance(rows, list) or not rows:
        return ["steps_required"]
    graph, total = {}, 0
    for row in rows:
        if not isinstance(row, dict):
            return ["invalid_step"]
        key, deps, cost = row.get("id"), row.get("depends_on"), row.get("cost")
        if not isinstance(key, str) or not key.strip() or key in graph or not isinstance(deps, list) or not all(isinstance(x, str) and x.strip() for x in deps) or len(set(deps)) != len(deps) or type(cost) is not int or cost < 0 or row.get("effect") not in ("read", "write") or type(row.get("approval")) is not bool:
            return ["invalid_step"]
        if row["effect"] == "write" and not row["approval"]:
            return ["approval_required"]
        graph[key] = set(deps)
        total += cost
    if total > budget:
        return ["budget_exceeded"]
    if any(not deps <= graph.keys() for deps in graph.values()):
        return ["unknown_dependency"]
    remaining = {k: len(deps) for k, deps in graph.items()}
    downstream = {k: [] for k in graph}
    for k, deps in graph.items():
        for dep in deps:
            downstream[dep].append(k)
    ready = deque(k for k, n in remaining.items() if n == 0)
    visited = 0
    while ready:
        k = ready.popleft()
        visited += 1
        for dependent in downstream[k]:
            remaining[dependent] -= 1
            if remaining[dependent] == 0:
                ready.append(dependent)
    return [] if visited == len(graph) else ["dependency_cycle"]


if __name__ == "__main__":
    import json
    import sys
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            errors = validate(json.load(f))
    except (IndexError, OSError, ValueError):
        errors = ["invalid_input_file"]
    print(json.dumps({"ok": not errors, "errors": errors}))
    sys.exit(bool(errors))
