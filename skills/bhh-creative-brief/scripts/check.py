def validate(d):
    if not isinstance(d, dict):
        return ["object_required"]
    duration, shots = d.get("duration_ms"), d.get("shots")
    if type(duration) is not int or duration <= 0 or d.get("aspect") not in ("9:16", "16:9", "1:1", "4:5") or not isinstance(shots, list) or not shots:
        return ["invalid_brief"]
    cursor = 0
    for s in shots:
        if not isinstance(s, dict) or type(s.get("start_ms")) is not int or type(s.get("end_ms")) is not int or not isinstance(s.get("visual"), str) or not s["visual"].strip():
            return ["invalid_shot"]
        if s["start_ms"] != cursor or s["end_ms"] <= cursor:
            return ["timeline_gap_or_overlap"]
        if s.get("rights") not in ("original", "licensed", "consent"):
            return ["unresolved_rights"]
        cursor = s["end_ms"]
    return [] if cursor == duration else ["duration_mismatch"]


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
