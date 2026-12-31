"""Takes the three programs as far to macOS as a PC without a Mac can: Blood's compiler makes the code for macos-arm64,
and clang makes objects of it. Apple's SDK is needed to link them, so this makes no program. It lists the functions
that the objects want from outside and stops when one belongs to Windows, X11 or CUDA.

    python scripts/check_macos.py [CLANG]
"""
import concurrent.futures
import pathlib
import re
import shutil
import struct
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROGRAMS = {"lab_app": "lab_app.main", "lab_cli": "lab_cli.main", "step_viewer": "step_viewer.main"}
# Not on a Mac: names of Windows, of X11 and of CUDA.
ELSEWHERE = re.compile(r"^(xcb_|cu[A-Z]|nv|blood_win_|SHGet|Drag|.*(FileW|LibraryExW|PropW|PtrW|PipeW)$)")


def symbols(obj):
    """The names in a Mach-O object: those it has and those it wants."""
    b = obj.read_bytes()
    assert b[:4] == b"\xcf\xfa\xed\xfe" and struct.unpack_from("<I", b, 4)[0] == 0x0100000C, f"{obj} is no arm64 object"
    at, has, wants = 32, set(), set()
    for _ in range(struct.unpack_from("<I", b, 16)[0]):
        kind, size = struct.unpack_from("<II", b, at)
        if kind == 2:
            table, count, text, _ = struct.unpack_from("<4I", b, at + 8)
            for i in range(count):
                name, what, _, _, value = struct.unpack_from("<IBBHQ", b, table + 16 * i)
                if what & 1 and not what & 0xE0:
                    word = b[text + name : b.index(b"\0", text + name)].decode()[1:]
                    (wants if what & 0x0E == 0 and value == 0 else has).add(word)
        at += size
    return has, wants


def main():
    clang = sys.argv[1] if len(sys.argv) > 1 else shutil.which("clang")
    if not clang:
        sys.exit("clang is needed")
    for name, entry in PROGRAMS.items():
        code = ROOT / "build" / "macos-check" / name
        shutil.rmtree(code, ignore_errors=True)
        code.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["blood", "build", entry, "--target", "macos-arm64", "--emit", "ir", "-o", str(code)], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)

        def make(f):
            out = f.with_suffix(".o")
            r = subprocess.run([clang, "-target", "arm64-apple-macos15", "-Wno-override-module", "-O1", "-c", str(f), "-o", str(out)], capture_output=True, text=True)
            return out if r.returncode == 0 else sys.exit(f"{f.name}: {r.stderr[:2000]}")

        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            objects = list(pool.map(make, sorted(code.glob("*.ll"))))
        has, wants = set(), set()
        for o in objects:
            a, b = symbols(o)
            has |= a
            wants |= b
        wants -= has
        (code / "wants.txt").write_text("\n".join(sorted(wants)) + "\n")
        wrong = sorted(w for w in wants if ELSEWHERE.search(w))
        print(f"{name}: {len(objects)} objects for macos-arm64, {len(wants)} functions from outside")
        if wrong:
            sys.exit("not on a Mac: " + ", ".join(wrong))


if __name__ == "__main__":
    main()
