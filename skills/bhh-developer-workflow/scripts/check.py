def validate(d):
    if not isinstance(d, dict):
        return ["object_required"]
    errors = []
    for key in ("files", "acceptance", "checks"):
        v = d.get(key)
        if not isinstance(v, list) or not v or not all(isinstance(x, str) and x.strip() for x in v):
            errors.append(key + "_required")
    if "files_required" not in errors:
        for p in d["files"]:
            q = p.replace(chr(92), "/")
            if q.startswith("/") or ":" in q or any(x in ("", ".", "..") for x in q.split("/")):
                errors.append("unsafe_path")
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
