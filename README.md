<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/logo/optotable-logo-dark.svg">
  <img src="docs/logo/optotable-logo-light.svg" alt="OptoTable" width="360">
</picture>

# OptoTable

OptoTable is a program for people who build optics: you plan lasers, mirrors, lenses and mounts on a lab table in 3D, see where the beams go and how wide they are,
and draw the setup as a 2D diagram for a paper or a lab book. It is made for students and researchers in optics and quantum labs.

**OptoTable was called LabSetup until version 0.0.27.** Its project files still end in `.labsetup`, and its settings folder still has the old name.

This is an early version, 0.1.0, written in the [Blood](https://github.com/anomalyco/blood) language. It has all 335 functions of the version before, v0.0.27, which was
written in Rust, and opens the same project files. **The Rust version 0.0.27 is the old version;** it is kept for reference and gets no new functions.
[docs/FUNCTION-MAP.md](docs/FUNCTION-MAP.md) is the list of what was taken over, and [docs/PLAN.md](docs/PLAN.md) tells how things work and what is decided.

**Without an NVIDIA card the processor draws the 3D view.** That works on every PC below and gives the same picture when it stands still. While it turns, its edges are
rougher, and on a slower PC it is less smooth. AMD and Intel graphics are not used for the 3D view.

## Install

The files are on the [releases page](https://github.com/optotable/OptoTable/releases). The `.msi` follows when it has been tried on a spare PC; until then take the `.zip`.

| | File | What it does |
|---|---|---|
| Windows 10, 11 | `OptoTable-0.1.0.msi`, **not published yet** | Installs for all users and removes an older LabSetup. Start menu, file type `.labsetup`, `optotable-cli` on the `PATH`, updates from inside the program |
| Windows 10, 11 | `OptoTable-v0.1.0-windows-x64.zip` | Unpack and start `optotable.exe`. Nothing is installed |
| Linux (Ubuntu 22.04, Debian 12, Fedora 36 or newer) | `OptoTable-v0.1.0-linux-x64.tar.gz` | Unpack and start `./optotable`. `INSTALL.txt` in it tells what the PC needs |
| macOS | none yet | The source passes the compiler, but nobody has started it on a Mac |

- **The processor needs AVX2:** Intel Core has it since 2013, AMD since 2015. Many Pentium, Celeron and Atom processors do not.
- The programs have no signature, so Windows may warn at the first start.
- The first start takes over the settings, own lists and bundles of LabSetup 0.0.27 once. Its folder is only read, so the old version still works
  after it is installed again. *Allow AI agents* has to be switched on again.
- **AI agents have to be connected again, once:** *Settings > Connect AI agents*. The command line has a new name and place, so the entry of
  LabSetup starts nothing any more. The tools are now called `optotable_...`.

## Run

```powershell
optotable                      # the window
optotable --2d my.labsetup     # a project, starting on the 2D page (--light: light theme)
optotable-cli help             # the command line
optotable-cli status           # all functions with their state
```

## Build and test

It builds on Windows and on Linux (x86-64). See "Linux and macOS" in [docs/PLAN.md](docs/PLAN.md) for macOS (Apple silicon).

**Windows:** you need Windows 10 or 11, Blood 0.0.27, clang 16 or newer, and the Visual Studio Build Tools with a Windows SDK.
In a terminal that was open before Blood was installed, first run:

```powershell
$env:Path = "$env:LOCALAPPDATA\Programs\Blood\bin;$env:Path"
$env:BLOOD_CC = "$env:LOCALAPPDATA\Programs\LLVM-23.1.7\bin\clang.exe"
```

```powershell
blood check
blood test
blood build lab_app.main --release -o build/optotable.exe
blood build lab_cli.main --release -o build/optotable-cli.exe
```

Run them from this folder: the programs look for the `library` folder next to them, one folder up, or here. `scripts/package_windows.ps1` makes the
installer and the `.zip` (it also needs WiX), and `scripts/check_windows_package.ps1` checks them without installing.

**Linux:** you need Blood 0.0.27, clang 19 or newer, wgpu-native 29 (the static library) in `/usr/local`, and the development packages that
Blood's `docs/targets.md` names. The commands are the same, without `.exe`. `sh scripts/package_linux.sh` makes the `.tar.gz`.

**macOS:** you need macOS 15, the Command Line Tools 16.3 or newer, and Blood 0.0.27. `sh scripts/package_macos.sh` makes `OptoTable.app` and a `.zip`.

## What works

- **Window:** ribbon, view bar, panels with tabs,
  bottom panel and status bar. 3D view with room, shadows and view cube (drag to turn, right drag or Shift to slide, wheel to
  zoom, click to select), and the 2D page. The Top view names the parts and measures the tables (Labels).
- **2D Diagram:** symbols, rectangles, ellipses, lines, texts, arrows, dimensions and beams drawn by hand, on the page of a
  project or on a page without any 3D part (File, New 2D Diagram). Move, resize, turn, group, order, copy and undo;
  `Ctrl` and `Shift` keep sides equal and angles straight. Several pages, a Check tab, real or thin beam width, colour or black and white.
  Tabs can be dragged to another side; the arrangement is kept, and "Reset Panel Layout" brings the first one back.
- **Export:** SVG of a page and PNG of the 3D view or the page, each with a sheet that shows the choices.
- **Editing:** open, save, undo and redo. Move and turn parts with the mouse in 3D, Top and Split view: they go from
  hole to hole and by 15 degrees (Shift: freely), posts slide in their holders, `Esc` puts them back. Arrow keys move a
  part by one hole. Select several with `Ctrl` or `Shift`; cut, copy, paste, duplicate, group, lock, delete. Every field
  of the properties can be typed. SVG and parts list export. Unsaved changes are asked about before they go.
- **Room and tables:** add or remove the room, any outline by numbers or pasted corners, doors and windows with real
  openings, walls that can be dragged. Tables and breadboards from presets, their shape, holes, legs and finish, zones
  drawn with the mouse or by numbers, and outlines from DXF drawings.
- **Constraints:** Mate, Flush, Concentric and Angle between faces, axes and holes, picked in the picture or in the part box.
  Moves respect them. A number typed during a drag moves the part by exactly that. Aim Mirror turns a mirror to a part or hole.
- **Library** (`A`): built-in and imported parts, stacks and saved bundles with drawn pictures, as tiles or rows, with
  own lists, filters and search. Click or drag one to a hole, onto a part it fits, or free on the table (Shift). The parts
  of the old LabSetup are shown too, marked "from LabSetup"; its folder is only read.
- **Import:** STEP files from a dialog, a folder, a link or dropped from the file manager, with a progress bar and Cancel, beside
  the window. A face that cannot be read is named. The connector wizard finds holes and suggests threads, and takes
  optical faces and laser heads. Imported parts are saved inside the project; LabSetup v0.0.27 opens it.
- **Catalog:** search in the vendor catalog file, a list, "Download & import", and an update that goes on where it stopped.
  The internet is used only after a button is pressed.
- **Seeing:** hide and isolate parts, a table or the walls, focus mode (`F11`, fills the screen), Measure, millimetres
  or inches, and the tree of joints and constraints of a part.
- **CAD parts:** STEP files become meshes in pure Blood, without step2glb or another CAD program. Projects of LabSetup
  with imported parts show them, with their colours; they can be selected, framed and moved like all others.
- **Panels:** the real problems of the project and the real parts list. Dark, light and high contrast. `Ctrl+K` finds
  every action, `?` shows all shortcuts.
- **Safe files:** autosave, recovery after a crash, saving beside the window, `Save as Folder`, older project versions. A save
  that fails leaves the project on disk as it was. If another window saved the file meanwhile, the program asks first.
- **Settings, Start Page, Reopen Last Project, What's New.** The settings are in `%APPDATA%\LabSetup-Blood`
  (Linux: `~/.config/labsetup-blood`), apart from those of the old version.
- **Large projects:** with 10000 parts an edit takes 36 ms in 3D and 33 ms with the 2D page open; the new page follows about
  0.3 s later, and the window says so until then.
- **AI agents:** 55 live commands over a pipe (Linux and macOS: a socket) that only the same user can open (`optotable-cli live`), an MCP server
  (`optotable-cli mcp`) and `optotable-cli agents install`. One undo step for each edit, a panel with Stop, and Allow or Deny in the
  window before a file is touched. Off until it is switched on in Settings.
- **Updates:** *Help > Check for Updates* shows a newer release. OptoTable from the Windows installer fetches it (with Cancel, and going on where it stopped), checks its size
  and SHA-256, and starts it. All other copies open its page.
- **Command line:** `info`, `list`, `bom`, `validate` (`--physics` for the setup check), `export-svg`, `catalog`, `status`,
  `convert` (STEP file to GLB file) and `import` (STEP file into a library folder).
- **Files:** reads and writes `.labsetup` files, format 3, the same as v0.0.27. Fields it does not know are kept or, when
  that is not possible, saving over the file is refused.
- **Beams:** mirrors, lenses, splitters, waveplates and stops, with beam size, power and polarization.

## Libraries for other Blood programs

| Library | What it does |
|---|---|
| [lab_step](lab_step/README.md) | STEP files to coloured meshes and GLB files |
| [lab_render](lab_render/README.md) | 3D pictures: light, shadows, camera, picking |
| [lab_cuda](lab_cuda/README.md) | the pictures of `lab_render`, drawn by an NVIDIA card |
| [lab_widgets](lab_widgets/README.md) | themes, icons, buttons, fields, menus, lists and a view cube for a window |

OptoTable itself uses the same code. `examples/step_viewer` is a small program made of `lab_step`, `lab_render` and `lab_widgets`: it shows a STEP file and saves it as GLB.

```powershell
blood build step_viewer.main --release -o build/step_viewer.exe
.\build\step_viewer.exe part.step          # --z-up when the file has z up
```

## Limits

- Joints that a project has are kept, shown and moved, but no button makes one (LabSetup v0.0.27 has none either).
- The 3D view is drawn by an NVIDIA card when the PC has one, and else by the processor; Settings > Graphics has the choice and says what is
  in use. Both give the same picture. While the view moves, the processor draws rougher edges. Cards of other makers are not used.
- With 10000 parts each zoom, click or drag on the 2D page itself takes about a quarter of a second, and the first picture of a room 0.6 s.
- Linux: file windows need zenity or kdialog, and the main window waits while one is open. With Wayland alone (no XWayland) files cannot be dropped.
- macOS: files cannot be dropped, and there is no NVIDIA card to choose.
- **Processors without AVX2** cannot run it.
- STEP layers that are only named (not hidden) are ignored.
- Blood is a very early language. [docs/BLOOD-NOTES.md](docs/BLOOD-NOTES.md) lists the faults we met.

## Licence

Copyright (C) 2026 narongrit1053. OptoTable and its libraries are free software under the **GNU Affero General Public License, version 3**, see
[LICENSE](LICENSE). You may use, change, share and sell it. If you share a changed version, or let others use it over a network, you must
give them its source under the same licence. There is no warranty.

These parts come from others and keep their own licence:

`lab_dialogs` holds code from Blood itself (MIT, see its `LICENSE`). The typeface in `library/fonts` is Inter (SIL Open
Font License 1.1, see the file next to it). The tone curve of the 3D view is a small sample of Tony McMapface by Tomasz
Stachowiak (MIT or Apache 2.0). The icons and the symbols of the 2D page were drawn for OptoTable.
The texts of these licences are in `packaging/licenses`. `.claude/skills/blood` comes with Blood (MIT).

## Compare with the old version

`scripts/compare_ui.py` opens both programs with the demo, takes pictures at two sizes in 3D and 2D, saves them side
by side with their difference, and prints where the main edges are.

`scripts/compare_glb.py` converts STEP files with this project and with the step2glb of v0.0.27 and compares size, area, volume,
gaps and colours. The results are in [docs/PLAN.md](docs/PLAN.md).
