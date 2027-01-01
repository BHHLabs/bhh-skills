#!/usr/bin/env python3
"""Read the bundled preset metadata, with no TTS, network or model import."""
import argparse
import json
from pathlib import Path

CATALOG = Path(__file__).resolve().parent.parent / "assets" / "voice-catalog.json"


def load_catalog():
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def resolve(engine, name):
    data = load_catalog()
    if engine not in data["engines"]:
        raise ValueError("Engine không có trong danh mục")
    for item in data["engines"][engine]["voices"]:
        if name == item["id"] or name in item["aliases"]:
            return item["id"]
    raise ValueError(f"Giọng {name!r} không thuộc {engine}; kiểm bằng --list-voices nếu dùng phiên bản khác")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--engine", choices=tuple(load_catalog()["engines"]))
    p.add_argument("--role", help="Vai trong suggested_roles; yêu cầu --engine")
    p.add_argument("--voice", help="Kiểm tra mã giọng; yêu cầu --engine")
    a = p.parse_args()
    data = load_catalog()
    if a.role or a.voice:
        if not a.engine or (a.role and a.voice):
            p.error("Chọn --engine và đúng một trong --role hoặc --voice")
        try:
            name = data["suggested_roles"][a.engine][a.role] if a.role else a.voice
            result = {"engine": a.engine, "voice": resolve(a.engine, name), "runtime_tested": False}
        except (ValueError, KeyError) as e:
            p.error(str(e))
    elif a.engine:
        result = {"engine": a.engine, **data["engines"][a.engine], "suggested_roles": data["suggested_roles"][a.engine]}
    else:
        result = data
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
