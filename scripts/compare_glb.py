"""Compares our STEP converter with step2glb, file by file.

    python scripts/compare_glb.py <folder with STEP files> <work folder> --step2glb <step2glb.exe>

Vendor files stay where they are: only numbers are printed. The work folder gets the GLB files. Both
converters use 0.05 mm and 0.1 rad. A copy of a file (same content) is measured once.
Needs numpy and scipy.
"""
import argparse, concurrent.futures as cf, hashlib, json, os, re, struct, subprocess, sys, time
import numpy as np
from scipy.spatial import cKDTree

KIND = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}


def load(path, scene=0):
    """Triangles (n,3,3), corner directions (n,3,3) and the colour number of each triangle, plus the colours."""
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    data = b[28 + n:]
    colours, tri, nrm, col = {}, [], [], []

    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]
        w = {"SCALAR": 1, "VEC3": 3}[a["type"]]; d = np.dtype(KIND[a["componentType"]])
        at = v.get("byteOffset", 0) + a.get("byteOffset", 0); step = v.get("byteStride", d.itemsize * w)
        raw = np.lib.stride_tricks.as_strided(np.frombuffer(data, "u1")[at:], (a["count"], d.itemsize * w), (step, 1))
        x = np.frombuffer(raw.tobytes(), d)
        return x.reshape(-1, 3) if w == 3 else x

    def node(i, m):
        q = j["nodes"][i]
        if "matrix" in q: own = np.array(q["matrix"], float).reshape(4, 4).T
        else:
            x, y, z, w = q.get("rotation", [0, 0, 0, 1]); own = np.eye(4)
            own[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(q.get("scale", [1, 1, 1]))
            own[:3, 3] = q.get("translation", [0, 0, 0])
        m = m @ own
        if "mesh" in q:
            for p in j["meshes"][q["mesh"]]["primitives"]:
                pos = acc(p["attributes"]["POSITION"]).astype(float) @ m[:3, :3].T + m[:3, 3]
                nn = acc(p["attributes"]["NORMAL"]).astype(float) @ np.linalg.inv(m[:3, :3])
                ix = acc(p["indices"]).astype(int).reshape(-1, 3)
                c = "none"
                if "material" in p: c = tuple(round(x, 3) for x in j["materials"][p["material"]].get("pbrMetallicRoughness", {}).get("baseColorFactor", [1, 1, 1, 1]))
                tri.append(pos[ix]); nrm.append(nn[ix]); col.append(np.full(len(ix), colours.setdefault(c, len(colours))))
        for c in q.get("children", []): node(c, m)

    for r in j["scenes"][scene]["nodes"]: node(r, np.eye(4))
    return np.concatenate(tri), np.concatenate(nrm), np.concatenate(col), list(colours)


def measure(path):
    t, n, c, colours = load(path)
    # Corners at one place are one corner; 0.1 micrometre is less than a float can tell at these sizes.
    p = t.reshape(-1, 3)
    uniq, ids = np.unique(np.round(p, 4) + 0.0, axis=0, return_inverse=True)
    pairs = cKDTree(uniq).query_pairs(0.0003, output_type="ndarray")
    if len(pairs):
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        ids = connected_components(coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), (len(uniq),) * 2), False)[1][ids.ravel()]
    ids = ids.reshape(-1, 3)
    keep = (ids[:, 0] != ids[:, 1]) & (ids[:, 1] != ids[:, 2]) & (ids[:, 2] != ids[:, 0])
    ids = ids[keep]
    e = np.concatenate([ids[:, [0, 1]], ids[:, [1, 2]], ids[:, [2, 0]]])
    k = np.sort(e, axis=1); fwd = np.where(e[:, 0] < e[:, 1], 1, -1)
    _, at, cnt = np.unique(k, axis=0, return_inverse=True, return_counts=True)
    way = np.bincount(at.ravel(), fwd)
    x = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(x, axis=1)
    big = a > 1e-6
    against = (np.einsum("ij,ij->i", x, n.sum(1)) < 0) & big
    return dict(tri=len(t), lo=p.min(0), hi=p.max(0), area=a.sum() / 2, vol=np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6,
                open=int((cnt % 2 == 1).sum()), twist=int(((cnt == 2) & (way != 0)).sum()), against=int(against.sum()), colours=len([c for c in colours if c != "none"]), bytes=os.path.getsize(path), t=t, x=x, a=a, names=colours)


def flipped(o, r):
    """Area of our triangles that point against the reference surface next to them, in mm2."""
    rng = np.random.default_rng(1)
    pick = lambda m, n: rng.choice(len(m["t"]), n, p=m["a"] / m["a"].sum())
    def points(m, i):
        w = rng.dirichlet((1, 1, 1), len(i)); return np.einsum("ij,ijk->ik", w, m["t"][i]), m["x"][i] / m["a"][i][:, None]
    p, n = points(o, pick(o, 20000)); q, k = points(r, pick(r, 600000))
    d, j = cKDTree(q).query(p, 24)
    dot = np.einsum("ik,ijk->ij", n, k[j])
    return float(((dot < -0.5).all(1)).mean() * o["area"]), float(np.percentile(d[:, 0], 99.9))


def one(path, a):
    name = re.sub(r"^ThorLabs - ", "", os.path.splitext(os.path.basename(path))[0])
    up = "y" if "thorlabs" in path.lower() else "z"
    ref, own = os.path.join(a.work, name + ".ref.glb"), os.path.join(a.work, name + ".own.glb")
    r = subprocess.run([a.step2glb, path, ref, "-l", "0.05", "-a", "0.1", "--source-up", up], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if r.returncode: return name, "step2glb failed: " + r.stderr.strip()
    js = json.loads(r.stdout.strip().splitlines()[-1])
    if os.path.exists(own): os.remove(own)
    t = time.time()
    o = subprocess.run([a.cli, "convert", path, own, "--up", up], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=a.limit)
    t = time.time() - t
    if not os.path.exists(own): return name, "ours failed: " + (o.stderr or o.stdout).strip()[:300]
    m, k = measure(own), measure(ref)
    m["sec"], k["sec"] = t, js["seconds"]["total"]
    f = re.search(r"(\d+) read, (\d+) skipped", o.stdout)
    m["faces"], m["skip"] = int(f[1]), int(f[2]); k["faces"], k["skip"] = js["faces"], js["unmeshed_faces"]
    m["colours"] = int(re.search(r"colours: +(\d+)", o.stdout)[1])  # faces without a colour get LabSetup's black
    m["flip"], m["far"] = flipped(m, k)
    m["warn"] = o.stderr.strip()
    return name, (m, k)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="+"); ap.add_argument("work"); ap.add_argument("--step2glb", required=True)
    ap.add_argument("--cli", default="build/optotable-cli.exe"); ap.add_argument("--only", default=""); ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--limit", type=float, default=60)
    a = ap.parse_args(); a.cli = os.path.abspath(a.cli); os.makedirs(a.work, exist_ok=True)
    seen, files = set(), []
    for top in a.folder:
        for d, sub, fs in os.walk(top):
            sub[:] = [s for s in sub if s != ".git"]
            for f in sorted(fs):
                if not re.search(r"\.ste?p$", f, re.I) or a.only not in f: continue
                h = hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest()
                if h not in seen: seen.add(h); files.append(os.path.join(d, f))
    print("Each cell: ours / step2glb. Lengths in mm.\n")
    print("| File | Faces | Skipped | Triangles | Box differs | Area | Volume | Open edges | Flipped | Colours | Seconds | Verdict |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    bad, notes = 0, []
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        for name, r in ex.map(lambda f: one(f, a), files):
            if isinstance(r, str): print(f"| {name} | {r} |" + " |" * 10); bad += 1; continue
            m, k = r
            box = max(np.abs(m["lo"] - k["lo"]).max(), np.abs(m["hi"] - k["hi"]).max())
            da, dv = 100 * (m["area"] / k["area"] - 1), 100 * (m["vol"] / k["vol"] - 1)
            miss = [w for w, x in [("faces", m["skip"] > 0 or m["faces"] != k["faces"]), ("box", box > 0.1), ("area", abs(da) > 0.5), ("volume", abs(dv) > 0.5), ("open edges", m["open"] > k["open"]), ("flipped", m["flip"] > 0 or m["against"] > 0 or m["twist"] > k["twist"]), ("colours", m["colours"] != k["colours"]), ("time", m["sec"] > 10)] if x]
            bad += bool(miss)
            print(f"| {name} | {m['faces']} / {k['faces']} | {m['skip']} / {k['skip']} | {m['tri']} / {k['tri']} | {box:.4f} | {m['area']:.1f} / {k['area']:.1f} ({da:+.3f} %) | {m['vol']:.1f} / {k['vol']:.1f} ({dv:+.3f} %) | {m['open']} / {k['open']} | {m['flip']:.2f} mm2, {m['against']} | {m['colours']} / {k['colours']} | {m['sec']:.2f} / {k['sec']:.2f} | {'missed: ' + ', '.join(miss) if miss else 'ok'} |")
            notes.append(f"{name}: farthest sample {m['far']:.3f} mm from the reference, turned neighbours {m['twist']} / {k['twist']}, against own direction {m['against']} / {k['against']}" + (("\n  " + m["warn"].replace("\n", "\n  ")) if m["warn"] else ""))
    print("\n" + "\n".join(notes)); sys.exit(bad > 0)
