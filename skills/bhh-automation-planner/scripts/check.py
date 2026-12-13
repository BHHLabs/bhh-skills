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
        if not isinstance(key, str) or not key.strip() or key in graph or not isinstance(deps, list) or not all(isinstance(x, str) for x in deps) or len(set(deps)) != len(deps) or type(cost) is not int or cost < 0 or row.get("effect") not in ("read", "write") or type(row.get("approval")) is not bool:
            return ["invalid_step"]
        if row["effect"] == "write" and not row["approval"]:
            return ["approval_required"]
        graph[key] = set(deps)
        total += cost
    if total > budget:
        return ["budget_exceeded"]
    if any(not deps <= graph.keys() for deps in graph.values()):
        return ["unknown_dependency"]
    done = set()
    while len(done) < len(graph):
        ready = {k for k, deps in graph.items() if k not in done and deps <= done}
        if not ready:
            return ["dependency_cycle"]
        done.update(ready)
    return []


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
