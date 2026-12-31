"""Makes lab_cuda/kernels_ptx.blood from lab_cuda/kernels.c:  python scripts/build_kernels.py [--check] [CLANG]

Needed only after a change of kernels.c. It takes a clang that knows the target nvptx64 (LLVM 23.1.7 was used); neither the
CUDA toolkit nor an NVIDIA card. With --check nothing is written: it fails when the file in the repository is not what comes out.
A test of lab_cuda compares the fingerprint, so a forgotten run is found also without clang.
"""
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent / "lab_cuda"
FLAGS = "--target=nvptx64-nvidia-cuda -march=sm_75 -O3 -ffreestanding -nostdlib -ffp-contract=off -Wall -Wextra -Werror".split()


def clang(args):
    for c in args + [shutil.which("clang")] + sorted(map(str, Path(os.environ.get("LOCALAPPDATA", "."), "Programs").glob("LLVM-*/bin/clang.exe")), reverse=True):
        if c:
            return c
    sys.exit("no clang found; give its path")


def main(args):
    check = "--check" in args
    source = (HERE / "kernels.c").read_bytes().replace(b"\r", b"")
    out = subprocess.run([clang([a for a in args if a != "--check"]), *FLAGS, "-x", "c", "-S", "-", "-o", "-"], input=source, capture_output=True)
    if out.returncode:
        sys.exit(out.stderr.decode(errors="replace"))
    # Comments and empty lines only take room in the program.
    lines = [x.split("//")[0].rstrip() for x in out.stdout.decode().replace("\r", "").split("\n")]
    ptx = "\n".join(x.replace("\t", " ").strip() for x in lines if x.strip())
    if '"#' in ptx:
        sys.exit("the code has a sign that the text of Blood cannot hold")
    text = f'''/// The kernels as the driver takes them. Made from kernels.c by scripts/build_kernels.py; do not edit.
namespace lab_cuda

/// The SHA-256 of kernels.c, without carriage returns.
const MADE_FROM: str = "{hashlib.sha256(source).hexdigest()}"
const PTX: str = r#"{ptx}
"#
'''
    file = HERE / "kernels_ptx.blood"
    if check:
        if not file.exists() or file.read_bytes().replace(b"\r", b"").decode() != text:
            sys.exit("kernels_ptx.blood does not belong to kernels.c; run scripts/build_kernels.py")
        print("ok: kernels_ptx.blood is what kernels.c gives")
        return
    file.write_text(text, encoding="utf-8", newline="\n")
    print(f"{file.name}: {len(ptx)} bytes of PTX, kernels:", " ".join(x.split()[2].rstrip("(") for x in lines if ".entry" in x))


main(sys.argv[1:])
