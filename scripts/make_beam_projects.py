"""Writes testdata/beams.labsetup and beams.changed.labsetup: a made-up setup with splitters, wave plates, lenses, a
fiber and two lasers, and a second version of it to compare with. Takes no input and holds no user data."""
import copy
import json
import math
import zipfile
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "testdata"


def node(id, name, part, x, y, z, turn, **params):
    a = math.radians(turn) / 2
    return {"id": id, "name": name, "part": part, "parent": {"Platform": 1}, "attach": "Free", "position": [x, y, z], "rotation": [0.0, 0.0, math.sin(a), math.cos(a)],
            "shape": "Part", "finish": "AnodizedBlack", "params": params, "pickable": True, "locked": False}


project = {
    "schema_version": 3, "name": "Two lasers, splitters and a fiber",
    "room": {"outline": [[-3000.0, -2500.0], [3000.0, -2500.0], [3000.0, 2500.0], [-3000.0, 2500.0]], "wall_height": 3000.0, "wall_thickness": 150.0, "openings": []},
    "platforms": [{"id": 1, "name": "Table", "kind": "OpticalTable", "surface": "Stainless", "outline": {"Rectangle": {"size": [1500.0, 900.0]}}, "thickness": 210.0,
                   "top_height": 800.0, "position": [0.0, 0.0], "rotation_z": 0.0,
                   "hole_grid": {"pitch": [25.0, 25.0], "thread": "M6", "margin": 12.5, "origin": "Auto", "exclusions": []}, "support": {"Legs": {"size": 120.0, "inset": 150.0}}}],
    "nodes": [
        node(2, "Laser A", "generic:laser-head", -550.0, 0.0, 0.0, -90, beam_waist_mm=0.4, beam_pol_angle_deg=20.0, beam_wavelength_nm=780.0),
        node(3, "HWP1", "generic:hwp-1in", -300.0, 0.0, 75.0, -90, wp_angle_deg=11.0),
        node(4, "PBS1", "generic:pbs-cube-1in", -200.0, 0.0, 75.0, -90),
        node(5, "QWP1", "generic:qwp-1in", -120.0, 0.0, 75.0, -90, wp_angle_deg=30.0),
        node(6, "BS1", "generic:bs-cube-1in", -40.0, 0.0, 75.0, -90, bs_reflect=0.3),
        node(7, "L1", "generic:lens-1in", 60.0, 0.0, 75.0, -90, focal_length_mm=120.0),
        node(8, "Coupler", "thorlabs:PAF2/M", 250.0, 0.0, 50.0, -90, linked_to=9),
        node(9, "Fiber out", "generic:fiber-output", 300.0, -200.0, 50.0, 90),
        node(10, "D fiber", "thorlabs:PDA36A/M", 0.0, -200.0, 50.0, 90),
        node(11, "D side", "thorlabs:PDA36A/M", -40.0, 250.0, 50.0, 0),
        node(12, "M1", "generic:mirror-1in", -200.0, 150.0, 75.0, -135),
        node(13, "HWP2", "generic:hwp-1in", 40.0, 150.0, 75.0, -90, wp_angle_deg=22.5),
        node(14, "D top", "thorlabs:PDA36A/M", 200.0, 150.0, 50.0, -90),
        node(15, "Laser B", "generic:laser-head", -550.0, -350.0, 0.0, -90, beam_waist_mm=0.25, beam_wavelength_nm=633.0, beam_m2=1.2, beam_pol_ellipticity_deg=15.0),
        node(16, "L2", "generic:lens-1in", -250.0, -350.0, 75.0, -90, focal_length_mm=-80.0),
        node(17, "Coupler B", "thorlabs:PAF2/M", 100.0, -350.0, 50.0, -90, fiber_mfd_mm=0.8),
    ],
    "groups": [], "next_id": 18,
}


def write(name, doc):
    info = zipfile.ZipInfo("project.json", (2026, 1, 1, 0, 0, 0))
    with zipfile.ZipFile(DATA / name, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(info, json.dumps(doc, ensure_ascii=False))


write("beams.labsetup", project)
new = copy.deepcopy(project)
nodes = {n["id"]: n for n in new["nodes"]}
new["nodes"].remove(nodes[13])
new["nodes"].append(node(20, "L3, \"new\"", "generic:lens-1in", 420.0, 300.0, 75.0, 30, focal_length_mm=75.5))
nodes[7]["position"][0] += 12.345
nodes[7]["params"]["focal_length_mm"] = 150.0
nodes[12]["rotation"] = node(0, "", "", 0, 0, 0, -130)["rotation"]
nodes[5]["name"], nodes[5]["note"] = "QWP new", "turned\nby hand"
nodes[6]["finish"] = {"Painted": {"rgb": [1, 2, 3]}}
nodes[2]["params"].update(beam_wavelength_nm=795.0, beam_waist_mm=0.45)
nodes[15]["params"]["beam_on"] = False
plane = {"type": "plane", "origin": [0.0, 0.0, 0.0], "normal": [0.0, 0.0, 1.0]}
nodes[10]["attach"] = {"Constrained": {"constraints": [{"kind": "Mate", "child": plane, "parent": plane, "offset": 1.5, "angle": 0.25, "flip": False, "lock_rotation": False}]}}
table = new["platforms"][0]
table["position"], table["top_height"], table["rotation_z"] = [30.0, -4.0], 795.5, 0.02
table["outline"] = {"LShape": {"size": [1600.0, 900.0], "notch": [200.0, 100.5], "notch_corner": "XPosYPos"}}
table["hole_grid"]["exclusions"] = [{"name": "Post", "shape": {"Circle": {"center": [10.0, 20.5], "radius": 30.0}}}, {"name": "Box", "shape": {"Rect": {"center": [0.0, 0.0], "size": [50.0, 25.0]}}}]
second = copy.deepcopy(project["platforms"][0])
second.update(id=21, name="Board", kind="Breadboard", surface="BlackAnodized", outline={"Rectangle": {"size": [300.0, 300.0]}}, thickness=12.7, position=[0.0, 300.0], support={"OnPlatform": {"parent": 1, "standoff": 50.0}})
new["platforms"].append(second)
new["next_id"] = 22
write("beams.changed.labsetup", new)
