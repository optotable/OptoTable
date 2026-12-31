"""A demo project with CAD parts, for looking at the 3D view and measuring it.

    python scripts/make_cad_demo.py <library folder> <demo.labsetup> <out.labsetup> [part ...]

The library folder is one that `labsetup-cli import` has filled. The parts (by name, all without any) are put in
rows on the first table of the demo, in place of its own parts when --alone is given. The file holds the
definitions and meshes, so LabSetup opens it too. Vendor parts stay outside this repository.
"""
import io
import json
import re
import sys
import zipfile
from pathlib import Path

args = [a for a in sys.argv[1:] if a != "--alone"]
library, demo, out, names = Path(args[0]), args[1], args[2], args[3:]
defs = {}
for f in sorted((library / "parts").rglob("*.toml")):
    t = f.read_text(encoding="utf8")
    get = lambda k: re.search(rf'^{k} = "(.*)"$', t, re.M).group(1)
    defs[get("name")] = (get("id"), get("asset"), f)
doc = json.loads(zipfile.ZipFile(demo).read("project.json"))
if "--alone" in sys.argv:
    doc["nodes"] = []
table = doc["platforms"][0]
x, y, row = -480.0, -330.0, 0.0
used = {}
for name in names or list(defs):
    part, asset, file = defs[name]
    used[name] = (part, asset, file)
    glb = (library / "meshes" / (asset[7:] + ".glb")).read_bytes()
    js = json.loads(glb[20 : 20 + int.from_bytes(glb[12:16], "little")])
    ends = [js["accessors"][p["attributes"]["POSITION"]] for p in js["meshes"][0]["primitives"]]
    size = [max(e["max"][k] for e in ends) - min(e["min"][k] for e in ends) for k in (0, 1)]
    if x + size[0] > 580:
        x, y, row = -480.0, y + row + 40, 0.0
    doc["nodes"].append({"id": doc["next_id"], "name": name, "part": part, "parent": {"Platform": table["id"]}, "attach": "Free",
                         "position": [x + size[0] / 2, y + size[1] / 2, 0.0], "rotation": [0.0, 0.0, 0.0, 1.0], "shape": "Part",
                         "finish": "AnodizedBlack", "params": {}, "pickable": True, "locked": False})
    doc["next_id"] += 1
    x += size[0] + 40
    row = max(row, size[1])
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("project.json", json.dumps(doc))
    for asset in {a for _, a, _ in used.values()}:
        z.write(library / "meshes" / (asset[7:] + ".glb"), "parts/meshes/" + asset[7:] + ".glb")
    for part, asset, file in used.values():
        z.write(file, "parts/" + re.sub(r"[^\w.-]", "_", part) + ".toml")
print(len(doc["nodes"]), "parts in", out)
