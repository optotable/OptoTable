"""Builds and runs the examples in a workspace of their own, outside this repository.

    python scripts/try_outside.py [new empty folder]

The programs are those of examples/; only the source of each library changes, from a path to this repository's newest
commit. Nothing else of this repository is used, so what is not committed does not count.
"""
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="blood-outside-"))
APPS = ["step_to_glb", "one_picture", "one_window", "step_viewer"]
ENV = dict(os.environ, BLOOD_PKG_ALLOW_LOCAL="1")


def run(*args):
    r = subprocess.run(args, cwd=OUT, env=ENV, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(" ".join(Path(a).name if os.path.isabs(a) else a for a in args[:5]), "->", r.returncode)
    if r.returncode:
        sys.exit(r.stdout[-3000:] + r.stderr[-3000:])


def committed(name):
    return subprocess.run(["git", "show", "HEAD:" + name], cwd=HERE, capture_output=True, check=True).stdout.decode("utf-8")


OUT.mkdir(exist_ok=True)
if any(OUT.iterdir()):
    sys.exit(f"{OUT} is not empty")
rev = subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True, check=True).stdout.strip()
git = f'source: .Git {{ url: "{HERE.as_posix()}", rev: "{rev}", path: "\\1" }}'
for app in APPS:
    (OUT / app).mkdir()
    for f in subprocess.run(["git", "ls-tree", "--name-only", f"HEAD:examples/{app}"], cwd=HERE, capture_output=True, text=True).stdout.split():
        if not f.endswith("_tests.blood"):
            words = committed(f"examples/{app}/{f}")
            (OUT / app / f).write_text(re.sub(r'source: \.Path \{ path: "\.\./\.\./(\w+)" \}', git, words), encoding="utf-8", newline="\n")
(OUT / "workspace.blood").write_text('Workspace {\n    toolchain: "0.0.27"\n    members: [' + ", ".join(f'"{a}"' for a in APPS) + "]\n}\n", encoding="utf-8")
run("blood", "pkg", "lock")
run("blood", "check")
with ThreadPoolExecutor() as pool:
    list(pool.map(lambda app: run("blood", "build", app + ".main", "-o", app + ".exe"), APPS))
(OUT / "box.step").write_text(committed("testdata/step/box.step"), encoding="utf-8", newline="\n")
run(str(OUT / "step_to_glb.exe"), "box.step", "box.glb")
run(str(OUT / "one_picture.exe"), "box.png")
print("ok:", OUT, *(f"{f} {(OUT / f).stat().st_size} bytes" for f in ["box.glb", "box.png"]))
