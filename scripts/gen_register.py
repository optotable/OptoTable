"""Writes the register, the planned stubs, their tests and docs/FUNCTION-MAP.md.

    python scripts/gen_register.py <LabSetup folder> [--draft]

The list of functions comes from LabSetup's own Rust files. scripts/functions.txt says which Blood function
stands for each one. The script stops when either side has a row that the other does not know.
LabSetup's files are only read. --draft keeps rows whose code is not there yet as Planned.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
RUST = Path(sys.argv[1]) / "crates"
DRAFT = "--draft" in sys.argv
MARK = "// Made by scripts/gen_register.py. Change scripts/functions.txt instead of this file.\n"
# Files that only list or re-export other modules.
ONLY_LISTS = {"lab-core/lib", "lab-geom/lib", "lab-file/lib"}

TYPES = {"Doc": "lab_core.Document", "Cmd": "lab_core.Command", "-": ""}
ARGS = {"d": "d: lab_core.Document", "parts": "parts: lab_core.Parts", "t": "t: lab_optics.Trace", "ids": "ids: Vec<u64>",
        "id": "id: u64", "path": "path: str", "at": "at: math.DVec3"}
DEFAULTS = {"str": '""', "u64": "0", "f64": "0.0", "bool": "false", "math.DVec2": "math.DVec2.ZERO", "math.DVec3": "math.DVec3.new(0.0, 0.0, 0.0)",
            "lab_core.Document": 'lab_core.Document.new("test")', "lab_core.Parts": "lab_core.Parts {}", "lab_core.Params": "lab_core.Params {}",
            "lab_core.Parent": ".Room", "lab_optics.Trace": "lab_optics.Trace {}", "lab_geom.TriMesh": "lab_geom.TriMesh {}",
            "lab_core.Room": "lab_core.Room.standard()"}


def text(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$") + '"'


def read(name):
    return (RUST / name).read_text(encoding="utf-8")


def snake(name):
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


def one_line(comment):
    s = re.sub(r"\s*\([^()]*(?:PLAN|SPEC|DESIGN|POLA)[^()]*\)", "", comment)
    s = re.sub(r"^M\d+ [A-Z][.:] ", "", s).replace("`", "").replace("[", "").replace("]", "")
    m = re.match(r"(.*?[^.])(?:\. |\.$|: |$)", s)
    return m.group(1).strip()


def rust_rows():
    """id -> (title, area, source) of every LabSetup function, in LabSetup's order."""
    rows = {}
    src = "lab-app/src/actions.rs"
    for m in re.finditer(r'^\s*a\("([^"]+)", "((?:[^"\\]|\\.)*)", "([^"]+)"', read(src), re.M):
        rows[m[1]] = (m[2], "App action: " + m[3], src)
    src = "lab-core/src/command.rs"
    body = re.search(r"pub enum Command \{(.*?)\n\}", read(src), re.S)[1]
    for m in re.finditer(r"^    ([A-Z]\w*)", body, re.M):
        rows["command." + snake(m[1])] = (snake(m[1]).replace("_", " ").capitalize(), "Edit command", src)
    src = "lab-app/src/live/tools.rs"
    for m in re.finditer(r'cmd: "([^"]+)",.*?group: Group::(\w+),.*?summary:\s*"((?:[^"\\]|\\.)*)"', read(src), re.S):
        rows["live." + m[1]] = (m[3].replace('\\"', '"'), "Live command: " + m[2], src)
    src = "lab-app/src/bin/labsetup-cli.rs"
    usage = re.search(r'const USAGE: &str = "(.*?)";', read(src), re.S)[1]
    for name in re.findall(r"--(help|version)", usage.split("info")[0]):
        rows["cli." + name] = ("labsetup-cli --" + name, "Command line", src)
    for m in re.finditer(r"^  labsetup-cli (\w[\w-]*) +(.*)$", usage, re.M):
        for sub in (m[2].split(" | ") if m[1] == "agents" else [""]):
            name = (m[1] + " " + sub).strip()
            rows["cli." + name] = ("labsetup-cli " + name, "Command line", src)
    for f in sorted(RUST.glob("lab-*/src/**/*.rs")):
        crate = f.relative_to(RUST).parts[0]
        name = crate + "/" + f.relative_to(RUST / crate / "src").as_posix()[:-3]
        if name in ONLY_LISTS or "/bin/" in name or name.endswith("tests"):
            continue
        head = []
        for line in f.read_text(encoding="utf-8").splitlines():
            if not line.startswith("//!") or (head and line == "//!"):
                break
            head.append(line[3:].strip())
        title = one_line(" ".join(head)) if head else {"mod": "The live commands", "main": "The program start"}[name.split("/")[-1]]
        rows[name] = (title, "Module: " + crate, f.relative_to(RUST).as_posix())
    return rows


def ours():
    rows = {}
    for n, line in enumerate((HERE / "scripts/functions.txt").read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        cells = [c.strip() for c in line.split(" | ")] + ["", "", ""]
        if cells[0] in rows:
            sys.exit(f"functions.txt:{n}: {cells[0]} is there twice")
        rows[cells[0]] = cells[1:4]
    return rows


def signature(sig):
    """'lab_core.f(d, x: u64) Cmd' -> package, name, [(name, type)], return type."""
    m = re.fullmatch(r"(lab_\w+)\.([\w.]+)\((.*)\)\s+(.*)", sig)
    if not m:
        sys.exit("cannot read the signature " + sig)
    args, depth, cell = [], 0, ""
    for c in m[3] + ",":
        depth += (c in "<(") - (c in ">)")
        if c == "," and depth == 0:
            if cell.strip():
                a = ARGS.get(cell.strip(), cell.strip())
                args.append(tuple(a.split(": ", 1)) if ": " in a else (a, "?"))
            cell = ""
        else:
            cell += c
    return m[1], m[2], args, TYPES.get(m[4].strip(), m[4].strip())


def default(t):
    if t.startswith("Vec<"):
        return "[]"
    return ".None" if t.startswith("Option<") else DEFAULTS[t]


def main():
    rust, table = rust_rows(), ours()
    commands = table.pop("command.*")
    table.update({i: commands for i in rust if i.startswith("command.")})
    lost, extra = [i for i in rust if i not in table], [i for i in table if i not in rust]
    if lost or extra:
        sys.exit(f"No Blood function for: {lost}\nNot in LabSetup: {extra}")

    code = {}
    for p in HERE.glob("lab_*"):
        code[p.name] = "\n".join(f.read_text(encoding="utf-8") for f in sorted(p.glob("*.blood")) if not f.name.startswith("planned"))
    tests = {p + ": " + t for p, c in code.items() for t in re.findall(r'^test "((?:[^"\\]|\\.)*)"', c, re.M)}

    features, stubs, wrong = [], {}, []
    for id, (title, area, source) in rust.items():
        sig, test, note = table[id]
        first = id
        while sig.startswith("= "):
            first = sig[2:]
            sig, test2, note2 = table[first]
            test, note = test or test2, note or note2
        package, name, args, returns = signature(sig)
        there = re.search(r"^\s*pub fn " + re.escape(name) + r"\b(?!\.)(.*?)(?: needs .*?)?(?: fails .*?)?(?: \{.*)?$", code[package], re.M)
        if test:
            if not there:
                wrong.append(f"{id}: no function {package}.{name}")
            if test not in tests:
                wrong.append(f"{id}: no test '{test}'")
            if DRAFT and wrong and wrong[-1].startswith(id + ":"):
                test, note = "", "being written"
            shown = f"{package}.{name}" + (there[1] if there else "()")
        else:
            if there:
                wrong.append(f"{id}: {package}.{name} exists, but the row says Planned")
            own = lambda t: t.replace(package + ".", "")
            args = [(a, own(t), t) for a, t in args]
            line = f"{name}({', '.join(f'{a}: {t}' for a, t, _ in args)})" + (f" -> {own(returns)}" if returns else "")
            shown = package + "." + line
            seen = stubs.setdefault(package, {})
            if name not in seen:
                seen[name] = (first, rust[first][0], line, f"{name}({', '.join(own(default(t)) for _, _, t in args)})", returns)
        features.append((id, title, area, "crates/" + source, f"{package}.{name}", test, note, shown))
    if wrong:
        print("\n".join(wrong))
        if not DRAFT:
            sys.exit(1)

    for package in code:
        for f in ("planned.blood", "planned_tests.blood"):
            (HERE / package / f).unlink(missing_ok=True)
        if package not in stubs:
            continue
        out = MARK + f"namespace {package}\n"
        checks = MARK + f'namespace {package}\n\ntest "the planned functions of {package} say that they are not built" {{\n'
        for id, title, line, call, returns in stubs[package].values():
            out += f"\n/// Planned ({id}): {title}.\npub fn {line} fails {{ lab_geom.NotBuilt }} {{ fail lab_geom.NotBuilt {{ id: {text(id)} }} }}\n"
            run = f"let _ = {call}?" if returns else f"{call}?"
            checks += f"    assert try {{ {run}; \"\" }} catch {{ lab_geom.NotBuilt {{ id }} => id }} == {text(id)}\n"
        if package == "lab_geom":
            out, checks = out.replace("lab_geom.NotBuilt", "NotBuilt"), checks.replace("lab_geom.NotBuilt", "NotBuilt")
        (HERE / package / "planned.blood").write_text(out, encoding="utf-8", newline="\n")
        (HERE / package / "planned_tests.blood").write_text(checks + "}\n", encoding="utf-8", newline="\n")

    out = MARK + "namespace lab_live\n\n/// Every LabSetup function, in LabSetup's order.\npub fn features() -> Vec<Feature> {\n    [\n"
    for id, title, area, source, function, test, note, shown in features:
        state = ".Working" if test else ".Planned"
        out += "        row(" + ", ".join([text(id), text(title), text(area), text(source), text(function), text(shown), state, text(test), text(note)]) + "),\n"
    (HERE / "lab_live/planned_features.blood").unlink(missing_ok=True)
    (HERE / "lab_live/features.blood").write_text(out + "    ]\n}\n", encoding="utf-8", newline="\n")

    working = sum(1 for f in features if f[5])
    md = ("# Function map\n\nMade from the register (`lab_live/features.blood`) by `scripts/gen_register.py`. Do not edit by hand.\n\n"
          f"{len(features)} LabSetup functions: {working} working, {len(features) - working} planned.\n"
          "")
    areas = {}
    for f in features:
        areas.setdefault(f[2], []).append(f)
    md += "\n| Area | Working | Planned |\n|---|---|---|\n"
    for area, fs in areas.items():
        n = sum(1 for f in fs if f[5])
        md += f"| {area} | {n} | {len(fs) - n} |\n"
    for area, fs in areas.items():
        md += f"\n## {area}\n\n| Id | LabSetup function | State | Blood function | Limits |\n|---|---|---|---|---|\n"
        for id, title, _, source, function, test, note, shown in fs:
            md += f"| `{id}` | {title.replace('|', '/')} | {'Working' if test else 'Planned'} | `{shown.replace('|', '/')}` | {note} |\n"
    (HERE / "docs/FUNCTION-MAP.md").write_text(md, encoding="utf-8", newline="\n")
    print(f"{len(features)} functions, {working} working, {len(features) - working} planned, {sum(map(len, stubs.values()))} stubs")


main()
