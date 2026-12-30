"""Conservative flat-SVG checks and offline previews. Not a general SVG sanitizer."""
import argparse
import base64
import html
import json
import math
import re
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
TAGS = {"svg", "g", "path", "rect", "circle", "ellipse", "polygon", "polyline", "line", "title", "desc"}
COMMON = {"fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin", "stroke-miterlimit",
          "fill-rule", "clip-rule", "opacity", "fill-opacity", "stroke-opacity", "transform", "id"}
ATTRS = {
    "svg": {"viewBox", "width", "height", "preserveAspectRatio"},
    "path": {"d"}, "rect": {"x","y","width","height","rx","ry"},
    "circle": {"cx","cy","r"}, "ellipse": {"cx","cy","rx","ry"},
    "polygon": {"points"}, "polyline": {"points"}, "line": {"x1","y1","x2","y2"},
}
COLOR = re.compile(r"#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?|black|white|none", re.I)
NUM = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
NUM_LIST = re.compile(r"^[\s,0-9eE.+-]+$")
MAX_BYTES = 256*1024
SIZES = (16, 32, 48, 128, 256)


def audit(data):
    errors, warnings, colors = [], [], set()
    root = None
    if len(data) > MAX_BYTES:
        return None, {"errors": ["file exceeds 256 KiB"], "warnings": [], "colors": []}
    try:
        text = data.decode("utf-8-sig")
        if re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b|<\?(?!xml\s)", text, re.I):
            raise ValueError("DTD/entity/processing instruction not supported")
        root = ET.fromstring(text)
        if root.tag != f"{{{NS}}}svg":
            raise ValueError("root must be an SVG namespace element")
        vb = root.get("viewBox", "").replace(",", " ").split()
        if len(vb) != 4 or not all(math.isfinite(float(v)) for v in vb) or min(map(float, vb[2:])) <= 0:
            raise ValueError("positive finite four-number viewBox required")
        shapes = 0
        for index, elem in enumerate(root.iter()):
            tag = elem.tag.removeprefix(f"{{{NS}}}")
            if index > 1000: raise ValueError("too many elements")
            if elem.tag != f"{{{NS}}}{tag}" or tag not in TAGS or (tag == "svg" and elem is not root):
                errors.append(f"unsupported element: {tag}")
                continue
            if tag not in {"svg","g","title","desc"}:
                shapes += 1
            if tag not in {"title","desc"} and elem.text and elem.text.strip():
                errors.append(f"unexpected text in {tag}")
            if elem.tail and elem.tail.strip():
                errors.append("unexpected trailing text")
            if tag in {"title","desc"} and list(elem):
                errors.append(f"{tag} must contain plain text")
            for key, value in elem.attrib.items():
                if key not in ATTRS.get(tag,set()) | COMMON:
                    errors.append(f"unsupported attribute: {key}")
                    continue
                if key in {"fill","stroke"}:
                    if not COLOR.fullmatch(value):
                        errors.append(f"unsupported paint: {value[:80]}")
                    elif value.lower() != "none":
                        colors.add(value.lower())
                elif key == "id":
                    if not re.fullmatch(r"[A-Za-z_][\w.-]*",value): errors.append("invalid id")
                elif key == "d":
                    if not re.fullmatch(r"[MmZzLlHhVvCcSsQqTtAaEe0-9\s,.+-]+",value) or not re.match(r"\s*[Mm]",value):
                        errors.append("unsupported path syntax")
                elif key == "transform":
                    if not re.fullmatch(r"\s*(?:(?:matrix|translate|scale|rotate|skewX|skewY)\([0-9eE\s,.+-]+\)\s*,?\s*)+",value):
                        errors.append("unsupported transform")
                elif key in {"viewBox","points"}:
                    if not NUM_LIST.fullmatch(value): errors.append(f"invalid {key}")
                elif key == "preserveAspectRatio":
                    if not re.fullmatch(r"(?:none|x(?:Min|Mid|Max)Y(?:Min|Mid|Max)(?: (?:meet|slice))?)",value):
                        errors.append("invalid aspect ratio")
                elif key in {"fill-rule","clip-rule","stroke-linecap","stroke-linejoin"}:
                    valid = {"fill-rule":{"nonzero","evenodd"},"clip-rule":{"nonzero","evenodd"},
                             "stroke-linecap":{"butt","round","square"},"stroke-linejoin":{"miter","round","bevel"}}
                    if value not in valid[key]: errors.append(f"invalid {key}")
                elif not re.fullmatch(NUM,value) or not math.isfinite(float(value)):
                    errors.append(f"invalid numeric {key}")
                elif key in {"opacity","fill-opacity","stroke-opacity"} and not 0 <= float(value) <= 1:
                    errors.append(f"invalid opacity {key}")
                elif key in {"width","height","r","rx","ry","stroke-width"} and float(value) < 0:
                    errors.append(f"negative {key}")
        if not shapes: errors.append("no drawable shapes")
        if len(colors) > 3: warnings.append("more than three explicit paints; review color count")
        if shapes > 30: warnings.append("many shapes; inspect legibility at 16 px")
        if not colors: warnings.append("no explicit non-transparent paint; default fill may be black")
    except (ET.ParseError, UnicodeError, ValueError, OverflowError) as exc:
        errors.append(str(exc))
    return root, {"errors": errors, "warnings": warnings, "colors": sorted(colors),
                  "scope": "static flat-SVG subset; not geometry, render, accessibility or trademark certification"}


def checked(data):
    root, result = audit(data)
    if result["errors"]:
        raise ValueError("; ".join(result["errors"]))
    return root


def mono(data, color):
    if not COLOR.fullmatch(color) or color.lower()=="none":
        raise ValueError("choose a solid hex, black or white")
    root=checked(data)
    if root.get("fill") is None: root.set("fill", color)
    for elem in root.iter():
        for k in ("fill","stroke"):
            if k in elem.attrib and elem.get(k).lower() != "none": elem.set(k,color)
    return ET.tostring(root, encoding="utf-8")


def preview(data, label):
    checked(data)
    b64=base64.b64encode(data).decode("ascii")
    rows=[]
    for bg in ("#FFFFFF","#15202B"):
        cells="".join(f'<figure><img width="{s}" height="{s}" src="data:image/svg+xml;base64,{b64}" alt=""><figcaption>{s}px</figcaption></figure>' for s in SIZES)
        rows.append(f'<section style="background:{bg};color:{"#222" if bg=="#FFFFFF" else "#FFF"}">{cells}</section>')
    return f'''<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'"><title>Logo preview</title><style>body{{font:16px system-ui;margin:24px}}section{{display:flex;gap:20px;flex-wrap:wrap;padding:16px;border:1px solid #aaa}}figure{{margin:0;text-align:center;align-self:center}}img{{display:block;object-fit:contain}}figcaption{{margin-top:8px}}</style><h1>{html.escape(label)}</h1><p>Kiểm tra bằng mắt ở kích thước thật. Không tự kết luận đạt.</p>{"".join(rows)}</html>'''


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sp=parser.add_subparsers(dest="cmd",required=True)
    for name in ("audit","preview","mono"):
        p=sp.add_parser(name);p.add_argument("input",type=Path)
        if name!="audit":p.add_argument("--out",type=Path,required=True)
        if name=="mono":p.add_argument("--color",required=True)
    a=parser.parse_args(argv)
    try:
        data=a.input.read_bytes()
        if a.cmd=="audit":
            _,res=audit(data);print(json.dumps(res,ensure_ascii=False,indent=2));return int(bool(res["errors"]))
        if a.input.resolve()==a.out.resolve():raise ValueError("output cannot overwrite input")
        output=mono(data,a.color) if a.cmd=="mono" else preview(data,a.input.name).encode("utf-8")
        with a.out.open("xb") as f:f.write(output)
        print(a.out);return 0
    except (OSError,ValueError) as exc:
        print(f"Error: {exc}",file=sys.stderr);return 2


if __name__=="__main__":raise SystemExit(main())
