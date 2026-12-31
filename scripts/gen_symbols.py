"""Writes lab_draw/symbol_data.blood from LabSetup's symbol files.

    python scripts/gen_symbols.py path/to/LabSetup
"""
import json, os, sys

root = os.path.join(sys.argv[1], "SVG components")
entries = json.load(open(os.path.join(root, "manifest.json"), encoding="utf-8"))["symbols"]
glass = lambda i: i.startswith(("cube-", "lens-", "plate-", "cavity-open")) or i in ("prism", "box-cell", "aperture")
text = lambda s: '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$").replace("\n", " ") + '"'
words = lambda l: "[" + ", ".join(text(x) for x in l) + "]"
num = lambda x: repr(float(x))
out = ["namespace lab_draw", "", "// Made by scripts/gen_symbols.py from LabSetup's \"SVG components\" folder. Do not change by hand.",
       "", "/// LabSetup's symbols, in its order.", "fn symbol_data() -> Vec<Symbol> {", "    ["]
for e in entries:
    file = open(os.path.join(root, "symbols", e["id"] + ".svg"), encoding="utf-8").read()
    inner = file[file.index(">") + 1:file.rindex("</svg>")].strip()
    b = e["bbox"]
    out.append(f'        Symbol {{ id: {text(e["id"])}, name: {text(e["name"])}, group: {text(e.get("group") or "Symbols")}, kinds: {words(e.get("kinds", []))}, '
               f'generators: {words(e.get("generators", []))}, parts: {words(e.get("parts", []))}, lo: math.DVec2 {{ x: {num(b[0])}, y: {num(b[1])} }}, '
               f'hi: math.DVec2 {{ x: {num(b[2])}, y: {num(b[3])} }}, length: {num(e.get("length") or 0)}, reversed: {str(e["beam_axis"] == "-y").lower()}, '
               f'glass: {str(bool(e.get("glass")) or glass(e["id"])).lower()}, drawing: {text(inner)} }},')
out += ["    ]", "}", ""]
open(os.path.join(os.path.dirname(__file__), "..", "lab_draw", "symbol_data.blood"), "w", encoding="utf-8", newline="\n").write("\n".join(out))
print(len(entries), "symbols")
