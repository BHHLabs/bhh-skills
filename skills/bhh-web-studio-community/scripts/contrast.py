#!/usr/bin/env python3
"""Check opaque sRGB #RRGGBB/#RGB pairs. No network, dependencies or file writes."""
import argparse
import json
import re
from pathlib import Path

THRESHOLDS = {"normal": 4.5, "large": 3.0, "nontext": 3.0}

def luminance(value):
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?", value):
        raise ValueError("Use opaque #RGB or #RRGGBB; composite alpha/gradients separately.")
    raw = value[1:]
    if len(raw) == 3:
        raw = "".join(c * 2 for c in raw)
    rgb = [int(raw[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return sum(c*w for c,w in zip(linear, (0.2126, 0.7152, 0.0722)))

def contrast(fg, bg):
    hi, lo = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)

def evaluate(data):
    if not isinstance(data, dict) or not isinstance(data.get("pairs"), list) or not data["pairs"]:
        raise ValueError("Expected a nonempty pairs list.")
    out = []
    seen = set()
    for pair in data["pairs"]:
        if not isinstance(pair, dict):
            raise ValueError("Each pair must be an object.")
        name, kind = pair.get("name"), pair.get("kind")
        if not isinstance(name, str) or not name.strip() or name in seen or not isinstance(kind, str) or kind not in THRESHOLDS:
            raise ValueError("Pair names must be unique and kinds are normal, large, nontext.")
        seen.add(name)
        ratio = contrast(pair.get("foreground"), pair.get("background"))
        minimum = THRESHOLDS[kind]
        out.append({"name": name, "ratio": round(ratio, 4), "minimum": minimum, "pass": ratio >= minimum})
    return out

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("palette", type=Path)
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(args.palette.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps({"pairs": result, "scope": "Declared solid sRGB pairs only; not a website accessibility certification."}, ensure_ascii=False, indent=2))
    return 0 if all(x["pass"] for x in result) else 1

if __name__ == "__main__":
    raise SystemExit(main())
