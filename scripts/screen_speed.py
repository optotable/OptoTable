"""How often a new picture reaches the screen: python scripts/screen_speed.py PRESENTMON.exe APP.exe [PAGE.labsetup]

Runs the program's own measurements (--time and so on) in its own window and lets Intel's PresentMon, which reads
Windows' own records, tell when each picture was shown. PresentMon is not part of this project:
https://github.com/GameTechDev/PresentMon (needs a member of "Performance Log Users"). Needs no other Python packages.
LABSETUP_BLOOD_DATA and LABSETUP_BLOOD_CACHE should name test folders. The window must not be covered."""
import csv, ctypes, os, subprocess, sys, tempfile

def refresh():
    mode = ctypes.create_string_buffer(220)
    ctypes.c_ushort.from_buffer(mode, 68).value = 220
    ctypes.windll.user32.EnumDisplaySettingsW(None, -1, mode)
    return ctypes.c_uint.from_buffer(mode, 184).value

def main(monitor, app, page=None):
    hz = refresh()
    print(f"main screen: {hz} Hz, one refresh is {1000 / hz:.1f} ms")
    cases = {"orbit": ["--time"], "part drag": ["--time-drag"], "split view": ["--split", "--time-drag"]}
    if page: cases["2D page"] = ["--2d", page, "--time-page"]
    for name, args in cases.items():
        out = os.path.join(tempfile.mkdtemp(), "frames.csv")
        run = subprocess.Popen([app] + args, stderr=subprocess.PIPE, text=True)
        look = subprocess.Popen([monitor, "--process_id", str(run.pid), "--output_file", out, "--no_console_stats",
            "--session_name", "labsetup", "--stop_existing_session"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try: said = run.communicate(timeout=60)[1].strip().splitlines()[-1]
        finally: run.kill()
        subprocess.run([monitor, "--terminate_existing_session", "--session_name", "labsetup"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try: look.wait(15)
        except subprocess.TimeoutExpired: look.kill()
        rows = []
        if os.path.exists(out):
            with open(out, encoding="utf-8-sig") as f: rows = [r for r in csv.DictReader(f) if None not in r.values()][85:-5]
        if not any(r["MsBetweenDisplayChange"] != "NA" for r in rows):
            sys.exit(f"{name}: PresentMon gave no pictures (its exit code: {look.returncode}). Is this account in \"Performance Log Users\" "
                "(or run as administrator)? Is the window visible and the screen on? A trace session that was left open can be "
                "in the way too: logman query -ets shows them, logman stop NAME -ets ends one.")
        gaps = sorted(float(r["MsBetweenDisplayChange"]) for r in rows if r["MsBetweenDisplayChange"] != "NA")
        mean = lambda key: sum(float(r[key]) for r in rows) / len(rows)
        each = sum(gaps) / len(gaps)
        print(f"{name:10} {1000 / each:5.1f} new pictures/s on {100000 / each / hz:3.0f} % of the refreshes; gap {each:.1f} ms, 95 % under {gaps[int(0.95 * len(gaps))]:.1f}, "
              f"longest {gaps[-1]:.1f}; graphics chip {mean('MsGPUBusy'):.1f} ms, and {mean('MsGPUWait'):.1f} ms for others\n           {said}")

if __name__ == "__main__": main(*sys.argv[1:])
