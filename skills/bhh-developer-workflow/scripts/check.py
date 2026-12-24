def validate(d):
    if not isinstance(d, dict):
        return ["object_required"]
    errors = []
    for key in ("files", "acceptance", "checks"):
        v = d.get(key)
        if not isinstance(v, list) or not v or not all(isinstance(x, str) and x.strip() for x in v):
            errors.append(key + "_required")
    if "files_required" not in errors:
        seen = set()
        for p in d["files"]:
            q = p.replace(chr(92), "/")
            if q.startswith("/") or ":" in q or any(ord(c)<32 for c in q) or any(x in ("", ".", "..") or x.rstrip(" .")!=x for x in q.split("/")):
                errors.append("unsafe_path")
            if q in seen:
                errors.append("duplicate_path")
            seen.add(q)
    return errors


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
