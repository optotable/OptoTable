# OptoTable: plan

OptoTable is written in the [Blood](https://github.com/anomalyco/blood) language. It began as a copy of the Rust LabSetup v0.0.27, function by function.

## This is the main project now

**Decided by the owner on 2026-12-31:** this project is the program, and development goes on here. The Rust version stops at v0.0.27 and is kept for
reference. What follows from that:

- **New functions are designed here**, with a place in this plan, code and a test. They are no longer copied from Rust. `docs/FUNCTION-MAP.md` and the
  register stay as the history of what was taken over.
- **It has its own version, from 0.1.0 on.** The number is in `lab_system/version.blood` and nowhere else; the manifests of the two programs must
  have the same, and a test checks that. Where `0.0.27` is still written it means the Rust version or the Blood compiler, which happen to have the same number.
- **It is an early version.** Below 1.0 things may change, and Blood itself is before its first firm version.
- **It is called OptoTable;** see "The name".
- **Its folders stay apart:** `LabSetup-Blood` for settings and own parts, and the variables `LABSETUP_BLOOD_...`. So nobody loses the settings of the
  Rust version, and going back to it is possible. A table is under "Linux and macOS".
- **The first start takes over what the Rust version knew, once:** settings, own lists, bundles, hidden parts, stock and the list of the catalog
  window, each only where this program has nothing of its own yet. `taken_over` in `settings.json` says that it is done. The folder of the Rust version is
  only read. *Allow AI agents* is never taken over: that is a permission, and it is given again by hand.

## The name

**Decided by the owner on 2026-12-31: the program is called OptoTable.** Until v0.0.27 it was LabSetup. In this plan "LabSetup" means the Rust version.
Nobody has checked yet whether the name is free as a trademark or a web address.

| New | Stays as it was, so that nothing of the user is lost |
|---|---|
| The name in the window, the texts, the Start menu and the list of installed programs | Project files `.labsetup`, their format, and `labsetup-modes` |
| The programs `optotable` and `optotable-cli`; the packages `OptoTable-...` | The folders for settings `LabSetup-Blood`, `labsetup-blood`, and the variables `LABSETUP_BLOOD_...` |
| The folder `Program Files\OptoTable`, the file type's inner name `OptoTable.Project` | The installer's UpgradeCode: OptoTable takes the place of LabSetup, and LabSetup 0.0.x offers it as an update |
| The entry `optotable` and the tools `optotable_...` for AI agents | The pipe and the socket `labsetup-blood-...`, which nobody sees |
| `OptoTable.app`, `org.optotable.app` | The source packages `lab_...`, the folder of this project |

- **AI agents have to be connected again once.** The old entry starts `labsetup-cli` in a folder that the installer removes. *Connect AI agents* writes
  `optotable` and takes out `labsetup` and `labsetup-blood`, but only when they start our own command line. An entry that starts another program is left alone.
- **The logo.** A red beam that a beam splitter turns into a T; the owner chose it on 2026-12-31. The icons are in `packaging/`, the full logo and the picture for GitHub in `docs/logo/`.
- **The repository** is `optotable/OptoTable`, in the organization `optotable`, public since 2026-12-31. The program looks for updates, bug reports and its source there. LabSetup 0.0.x looks only in
  `QOR-Quantum-Optics-Room`; [RELEASE.md](RELEASE.md) tells how it gets the update.
- **The licence** is the GNU Affero General Public License, version 3 (`LICENSE`). `lab_dialogs` stays MIT.

## Tools on this PC

| Tool | Where |
|---|---|
| Blood 0.0.27 | `%LOCALAPPDATA%\Programs\Blood\bin\blood.exe` (on the user `PATH`) |
| LLVM 23.1.7 (clang, lld-link) | `%LOCALAPPDATA%\Programs\LLVM-23.1.7\bin`, found through the user variable `BLOOD_CC` |
| Visual Studio 2022 Build Tools, Windows SDK 10.0.26100 | already installed |
| Blood skill for coding agents | `.claude/skills/blood/SKILL.md` (read it before you write `.blood` code) |

Terminals that were open before the install need `BLOOD_CC` and `PATH` set by hand.
Checked on 2026-12-30: a small program builds, passes its test and runs; a `ui.app.run` window opens on
Direct3D 12 (first build with packages 64 s, 1.4 MB exe, 97 MB of memory).

Blood is early pre-alpha and its Windows support is experimental. Pin the version (`toolchain: "0.0.27"`).

## The rule

Every function of the Rust LabSetup has a named place in this project: a module, a typed signature and a row in the register, with
real code and a test. Nothing pretends: a button that is shown does something.

## Packages

Dependencies point down only. All packages above the line are pure: `caps: []`, no window, no files.

| Blood package | Replaces | Holds |
|---|---|---|
| `lab_geom` | lab-geom | polygons, fillets, triangulation, walls, meshes and their levels of detail |
| `lab_core` | lab-core | document, units, hole grids, commands, undo history, presets, migration, validation |
| `lab_mates` | lab-mates | connectors, snapping, joints, constraints, beam-height stack solver |
| `lab_optics` | lab-optics | beam tracing, Gaussian beams, polarization, fiber coupling |
| `lab_step` | step2glb.exe, OpenCASCADE | **library:** STEP files to coloured meshes, and GLB files |
| `lab_render` | lab-viewport | **library:** draws a 3D scene into pixels; camera, picking |
| `lab_cuda` | lab-viewport | **library:** draws the scenes of `lab_render` on an NVIDIA card |
| `lab_parts` | lab-parts | generated part shapes |
| `lab_draw` | svg*.rs, dxf.rs, modes.rs, bom_rows.rs, diff.rs, preflight.rs, beam_paths.rs | 2D page, symbols, wide beams, SVG, DXF, BOM, compare, problems, modes |
| `lab_live` | actions.rs | the register of all functions, and the search of the palette |
| `lab_agent` | live/, agents.rs | the live commands and their answers, MCP, the settings files of AI agents |
|---|---|---|
| `lab_system` | none | what differs between Windows, Linux and macOS: folders, paths, names of keys and programs, typefaces |
| `lab_pipe` | live/ (pipe) | the connection that only the same user can open: a named pipe, or a Unix socket |
| `lab_file` | lab-file | `.labsetup` zip, folder projects, atomic save, autosave, settings |
| `lab_catalog` | lab-catalog | part definitions, search, vendor book |
| `lab_import` | lab-import | STEP files into the library folder, holes, shafts and snap points |
| `lab_view` | lab-viewport | a project as a scene, gizmos, zones, collisions, measuring |
| `lab_widgets` | lab-ui | **library:** themes, icons, buttons, fields, menus, lists and the view cube for a window |
| `lab_cli` | labsetup-cli | command line |
| `lab_app` | lab-app, lab-ui | desktop window, panels, actions |
| `lab_dialogs` | rfd | open and save dialogs: a copy of Blood's `ui.desktop` with one line changed (see BLOOD-NOTES.md); zenity or kdialog on Linux |
| `lab_frame` | none | the title bar, dropped files, full screen and the shapes of the pointer, for each system (see BLOOD-NOTES.md) |

Reuse Blood packages before writing helpers: `math` (`DVec3`, `DQuat`), `zip`, `std.json`, `toml`, `svg`, `mcp`,
`cli`, `sql.sqlite`, `fuzzy`, `ui`, `ui.app`.

### The libraries

Other Blood programs can use four of them, each with a README and its limits; three have an example that is built with everything else:

| Library | Needs | Short example |
|---|---|---|
| `lab_step` | `lab_geom`, `math` | `examples/step_to_glb` |
| `lab_render` | `lab_geom`, `math` | `examples/one_picture` |
| `lab_cuda` | `lab_render`, `math` | in its README |
| `lab_widgets` | `math`, `ui` | `examples/one_window` |

`examples/step_viewer` uses the three with an example and `lab_dialogs`; it draws with the processor, which is fast enough for one part. None of them knows `lab_core`, `lab_view` or `lab_app`, and OptoTable
itself uses the same code.

- **What stays with OptoTable.** `lab_view` turns a project into a `lab_render.Scene` and keeps gizmos, zones, collisions and
  measuring. `lab_app/fields.blood` joins a button or field to an action. `lab_app/theme.blood` has the sizes of our window
  and the colours of beams and handles.
- **Words of a lab in `lab_render`.** `Grid` (holes), `Wall` and `Face.table` stay there: the painter treats them in its innermost
  loops, and to take them out would cost time in every picture. A scene without them leaves them empty.
- **A path cannot leave the workspace** (Blood 0.0.27), so the examples are members of ours. A project elsewhere takes the
  libraries from git; `scripts/try_outside.py` proves it: it makes such a project in a new folder from the examples and the
  newest commit, and builds and runs it.

## Decisions

- **The document is the only truth**, as in LabSetup. Edits are commands with an inverse; views are drawn from the document.
- **Millimetres and radians, 64-bit numbers**, `+Z` up. Convert to `f32` only when drawing.
- **The same file format.** This project reads LabSetup's `.labsetup` files. Unknown JSON fields must survive a
  load and save; where that is not possible, saving over the file is refused.
- **3D pictures of our own.** `lab_render` draws the 3D picture itself, with a depth for each point, light, shadows
  and smooth edges, in plain Blood on all processor cores. The window shows it as an image. That painter is the pattern: `lab_cuda` draws the same
  picture on an NVIDIA card. Its C file for the card (`lab_cuda/kernels.c`) is needed because Blood 0.0.27 makes no code for cards. Exports,
  thumbnails, the part box and the command line always use the processor, so their files are the same on every PC.
- **Offline.** Networking packages are not dependencies. Downloads go through `curl`, as in LabSetup.
- **Original vendor CAD and private lab projects are not copied here.** Use the built-in demo.

## The register

`lab_live/features.blood` (low enough for the command line and the window to share it) lists every function with an id, a title, its area, the LabSetup source file and its state
(all are `Working`). It covers:

- the app actions in `crates/lab-app/src/actions.rs`
- the edit commands in `Command` (`crates/lab-core/src/command.rs`)
- the live and MCP commands in `crates/lab-app/src/live/tools.rs`
- the `labsetup-cli` commands
- the drag, panel and background functions that have no action id (one row per module in `lab-app/src` and `lab-viewport/src`)

It is written by `scripts/gen_register.py` from the Rust sources and `scripts/functions.txt`, together with
`docs/FUNCTION-MAP.md`. `optotable-cli status` prints it with counts. A test fails when an id is
listed twice, when a `Working` row names no test, or when the file and the register differ.

## The window

- LabSetup v0.0.27 was the pattern: same place, label, icon, size and state. Nothing is invented to fill a
  space.
- Two wished differences: no "Demo parts" button in the view bar, and a view cube with cut edges, light and shade, names
  that lie on its sides and a Home button.
- `lab_app/actions.blood` holds every app action with its label, shortcut and menu; `lab_app/ribbon.blood` the ribbon.
  Tests: each action of the register is in one menu, no shortcut is used twice, every action has a button that works.
- Drawing is a function of `State` alone, one file per area. The document changes only through `State.edit`.
- The colours are in `lab_widgets/theme.blood`, taken from LabSetup's `theme.slint`; those of beams and handles in `lab_app/theme.blood`.
- The picture is made again only when its stamp changes. While the view moves it is drawn with one look per point; 160 ms
  after the last move it is drawn once more with smooth edges.
- `optotable.exe --time` turns the 3D view 400 times, `--time-drag` drags a part of the demo, `--time-wall` a wall, and `--split` does either in
  the split view. On 2026-12-30 the picture took 3.6 ms at 1440x860 on a fast processor clock. Later that day the PC ran
  at half the clock (the old program then took 7.2 ms). In that state a drag, with pointer work, shadows and picture,
  takes 8.1 ms at 1440x860, 8.3 ms maximised and 9.5 ms maximised in the split view.
- After stage 4, on the same day at half the clock: a part drag takes 7.7 to 8.4 ms on average, a wall drag, which builds
  the whole scene again, 8.8 to 9.7 ms. The slowest single picture of 381 took 19 to 28 ms.
- While the view moves, a picture that takes more than 11 ms is drawn with fewer points the next time, down to half
  (`next_fine`). When it stands still it is as fine as the screen.
- Both programs start maximised on this PC: Windows does that, neither program asks for it.

## The goal

All 335 rows of the register are `Working`, each with a test, in Blood only: no Rust, no DLL and no `step2glb.exe` when
the program runs. One exception is accepted: the small C part of `lab_dialogs`, because Blood's own file dialogs do not
build here.

1. **Editing in the window**: move, rotate, select several, copy and paste, groups, hide and isolate, measure, library with
   the built-in parts, typed fields, relations, split view.
2. **3D converter and mesh engine**: STEP to triangles to GLB, and CAD parts in the 3D view, in Blood.
3. **Library**: catalog, STEP import window, connector wizard, thumbnails, bundles, collisions.
4. **Room and tables**: room, doors, windows, tables, zones, DXF outlines, constraints, aim mirror.
5. **Beams**: profile, paths, Beam Camera, fibre coupling, modes, compare, stock and prices.
6. **2D editor**: symbols, shapes, text, groups, moved labels, pages, SVG and PNG, names in the Top view.
7. **The rest**: autosave, settings, start page, live control, MCP, update check, big rooms, speed.

All seven are done. Nothing is left as planned.

Checked with made-up data only, because nothing else is on this PC:

- Spline surfaces, surfaces of revolution, ellipses and assemblies in STEP files (our own files; the 14 vendor files below
  have none), and a full catalog update (made-up pages, not the vendor's site).
- v0.0.27 has no command that tells the coupling and the best lens. They were compared with its window, to the digits it
  shows, and with the numbers in its own tests.

Intended differences to LabSetup v0.0.27:

- **Update check:** it shows the newest release and opens its page. It never downloads or installs, because this
  project has no releases. The daily check is off until it is switched on.
- **Live control:** the pipe is `labsetup-blood-<user>-<pid>` and the MCP entry `optotable`, so an agent that is set up
  for LabSetup never meets this program, nor the other way round.
- `live features` of a round mount such as PH40/M lists 11 faces, LabSetup 19: it also takes 8 narrow strips of the round
  side for flat faces.
- A laser that is a plain box in a project of format 1 has no beam. LabSetup says for ever that its beam is out of date; here
  it is not listed.
- **Drawn by the processor or an NVIDIA card, not by every graphics card.** Blood's window toolkit shows a picture but has no place for a 3D
  scene of our own on the card, so the picture is copied back from the card and shown.
- **Rooms with more than 500 parts:** a part without a CAD mesh is drawn as its box while it is smaller than a few points.
- A drawing page of more than 300 parts is made when it is shown, not after each edit in 3D. Above 1000 parts a worker makes it
  also while it is shown; until it is there the page says "Updating the page…".
- The Scene list has a row "Room" while the room is on. In LabSetup the room panel can only be opened again by a click on
  a wall, which is hard when the walls are out of the way.
- `F11` also fills the screen: the toolkit takes this key (BLOOD-NOTES.md, 11).
- "Report a bug" opens the same page as before, with "OptoTable" and the version in the text.
- The snap points of CAD parts have no use of their own, as in LabSetup: they are for joints, and no button makes a joint.
- 2D page: the outline of a mount can have one corner point twice where v0.0.27 has it once, or lie up to 1.6 mm beside it.
  Otherwise the drawings differ in the last digit at most, and most are the same byte for byte.
- 2D page: a button that can do nothing for what is selected is grey. A page can also be saved as PNG; LabSetup saves only
  the 3D view. The rows of the export sheet are split so that nothing runs over its edge.
- A page that is pulled along shows four
  arrows, because Windows has no closed hand.

- **Saving asks when the file changed on the disk** after it was opened, because another window or program saved it: Save As,
  Overwrite or Cancel. LabSetup overwrites it. After Overwrite or Save As the program goes on with what was asked before
  (close, new, open); Cancel ends that too. Save As goes on in the same way after "Couldn't save"; OK, Cancel and a closed file window end it.
- **A project folder is saved as a whole or not at all.** Each part file that was read has a mark. A part that is different now,
  or that is new under a name that will be written, brings the same question. All new contents are first written beside their targets
  (`.name.blood-tmp-...`); only when every target may be written are they put in place: parts, then
  `project.json`, and removals last. When a step fails, also a removal, the earlier contents come back. A part that did not change is not written.
  - A part that somebody else deleted is written again without a question: nothing of theirs is lost, and the project needs it.
  - The same content from somebody else is no change. `thumbnail.png` never brings the question, because it is only made from the project.
    For the same reason a picture that is read-only or held by another program stays as it is, and the rest is saved. No other file may be left out.
  - When somebody deleted `project.json` while the folder is open, the program says that it is gone and asks: Save As, Overwrite or Cancel.
    Overwrite writes the whole project into the folder again. Only the window that opened or saved this folder offers that; any other folder
    that is not empty and has no `project.json` is refused. A folder that is empty or gone is written again without a question.
  - Part files that could not be read, or that came later, are never deleted.
  - **What a power cut or a killed program can leave** is spare files, and nothing that is used is missing. Before `project.json` is in
    place: new parts beside the old project, which then shows the changed ones in their new form. After it: old part files that the new project
    does not use. The next open reads a spare part file like any other part of the project. It is no damage, and nothing is reported.
    When two files define the same part, the one with the name that a save gives counts, and before both the user's own library.
    A spare old definition of a part goes at the next save of a window that has this part in its library; other spare files stay and do no harm.
    Half-written files can lie there too; the next save removes those older than 10 minutes.
    A single `.labsetup` file has no such time: it is replaced in one step.
- Two windows write only the settings that were changed in each of them. In LabSetup the last window wins.
- **An agent's `snapshot`** writes new files and replaces PNG pictures, and nothing else. Its `undo` after an edit that changed
  nothing takes nothing back from the user. Of four clients that say nothing the oldest leaves after 5 seconds when all places
  are taken.
- Shortcuts also work with the Thai keyboard (Kedmanee), by the place of the key, and with Caps Lock.
- `agents install` and `uninstall` keep Windows line ends, a byte order mark and a remark behind `mcp_servers:`, and say so when
  an entry is written in a form that they cannot edit.
- "Hide Beams" on the 2D page changes only the 3D view, as in LabSetup; here a message says so. The same for "Show Mounts and
  Posts" when no mount is attached to an optic.

- Compare shows all the parts that changed in the picture. LabSetup selects them all and shows the first one large. From
  that distance the holes of the table fade out, in both programs at the same distance.
- A beam is calculated at once, not on a second thread: the made-up project with two lasers takes less than 1 ms.
- Walls: the walls that are in the way switch at once, they do not fade. A click on a wall selects the room, and with the
  room selected a drag moves the wall in steps of 10 mm (Alt: freely), as one undo step. LabSetup has only the numbers.
- Add Door and Add Window select the room, so that the fields of the new door are there.
- A drag of a zone changes the project once, when the pointer lets go. The card of the panel follows then.
- "Paste corners" shows the text of the clipboard before it is used; it cannot be typed there.
- Constrain: the part box opens in the corner of the picture, so that the panel beside it is whole on a small window.
  "+" keeps what was made. Cancel takes back the newest constraint only, and only when no other edit came after it.
  Changes to two parts while the panel is open are two undo steps. In LabSetup they join into one, and its Undo brings
  back only the first part.
- Escape during a drag first empties the typed number, then puts the part back.
- Several selected parts are not moved together when one of them is held by a joint. LabSetup lets them drift apart.
- Constraints that contradict each other have no solution. Where the part ends up then depends on rounding, in both programs.

- The catalog index is a file of our own (`catalog.index` in the cache folder), not SQLite: the reason is at the top of
  `lab_catalog/book.blood`.
- Own folders: `%APPDATA%\LabSetup-Blood` and `%LOCALAPPDATA%\LabSetup-Blood` (`LABSETUP_BLOOD_DATA` and
  `LABSETUP_BLOOD_CACHE` move them, `LABSETUP_BLOOD_THEIRS` names the LabSetup folder that is read).
- A few more collisions are found. LabSetup looks for them in a box whose edge lies exactly on the moved faces, so rounding
  decides whether they count, and some deep overlaps stay unseen. In four crowded test projects all its 103 collisions
  and 16 blocked beams were found here too, and 16 more collisions; the demo is equal.
- The product picture of a catalog part is loaded only for the part that was clicked.
- Faces that could not be read are listed when an import is done; LabSetup does not mention them.
- `export-svg` also draws the outlines of parts that came inside the project. The 0.0.27 command line leaves them out;
  its window draws them.
- What a STEP file hides (`INVISIBILITY`) stays out, unless everything is hidden.
- Only STEP files can be dropped, with the same message as LabSetup. A GLB file has no unit or upright direction that can
  be trusted.

## How editing works

- `lab_core/selection.blood` holds the selection, `clipboard.blood` and `moves.blood` what is done with it;
  `lab_mates/drag.blood`, `stack.blood`, `place.blood` and `edit.blood` turn a pointer or a typed text into one command;
  `lab_view/gizmo.blood`, `measure.blood`, `veil.blood` and `place.blood` find and show things in the picture. All are
  tested without a window. `lab_app` only connects them.
- A drag moves a copy of the project (`lab_app/dragging.blood`). The project changes once, when the pointer lets go.
- In the split view `State.camera` is the camera of the half under the pointer (`lab_app/split.blood`), so every function
  of the pointer works in both halves.
- Tests that send real pointer events (`ui.Scene.input_with`) guard the rows of the lists: see BLOOD-NOTES.md, 12.

## How rooms, tables and constraints work

- `lab_core` turns each field and button of the panels into one `Change` (command, label, what to select, what happened to
  doors). `lab_geom/walls.blood` makes closed walls with openings. `lab_app/table_panel.blood`, `zone.blood` and
  `walls.blood` connect them.
- `lab_mates/constraints.blood` is LabSetup's solver: each constraint in turn moves the part the least, up to 20 rounds.
  `joints.blood` holds the joints. `free_motion` says what is still free; drags, arrow keys and typed numbers go only
  there. `lab_view/feature.blood` finds the face, axis or hole under the pointer, for CAD parts with
  `lab_import/features.blood`.
- `lab_optics/aim.blood` turns the mirror until the traced beam meets the target.
- Numbers: `testdata/constraints.v0.0.27.tsv` (32 cases) and `aim.v0.0.27.tsv` (23) are poses that v0.0.27 itself gave through
  its live commands, compared within 1e-6 mm and rad. In 24 of the 32 the part comes to rest and must be equal; the other 8
  still moved when the rounds ended (constraints that contradict each other), and 3 of them end elsewhere here.
- `testdata/bench.labsetup` is made with our buttons, `bench27.labsetup` by v0.0.27: room, door, window, zones, custom table and
  constraints. `info`, `list` and `validate` of both programs are equal for both files.

## How beams work

- `lab_app/beam_store.blood` keeps the last beams of each laser. An edit does not change them: they turn pale and are "out
  of date" until Recalculate, Recalculate path or Calculate this laser. Problems, Properties, the page and the chart all
  use these kept beams, so one more row can appear in Problems after Recalculate. That was the 23rd row seen in stage 4,
  "Beam leaves table"; v0.0.27 goes from 22 to 23 at the same click.
- `lab_draw/beam_paths.blood` makes the tree of paths, 64 at most, and the caustic, waists, optics and power of one path.
  `lab_app/profile.blood` draws the chart as one SVG picture; words, dots and the readout lie on top of it.
- `lab_draw/beam_camera.blood` has the numbers and the picture of the spot, `lab_app/beam_cam.blood` the panel. Pins are
  part of the project (`beam_pins`, as in LabSetup).
- Stock and prices are in `stock.json` in the user's data folder, in LabSetup's format, and never in a project.
- Drags with the profile tab open take 7.6 to 8.4 ms for each picture on average, slowest 12.5 to 24.4 ms, about the same as the
  build before. How often a new picture is shown: see "How a picture reaches the screen".

## How the 2D page works

- `lab_core/drawing.blood` holds what a project saves of its page (`svg_export`, the same fields as LabSetup).
- `lab_draw/editor.blood` is the whole editor without a window: `Editor.down`, `move_to` and `up` take the pointer, `action`
  takes a word such as `rotate:90`, `checks` finds problems. Every change is made on a draft; `lab_app/diagram.blood`
  gives it to `State.edit` when the pointer lets go, so one drag is one undo step.
- `render.blood` and `notes.blood` write the SVG. The window draws the same SVG: `letters.blood` turns texts into outlines
  and `dashes.blood` cuts dashed lines, because Blood's SVG renderer knows neither. `lab_app/bands.blood` draws it
  in bands at the same time, for the window, the preview and the PNG.
- `lab_app/page_worker.blood`: with more than 1000 parts an edit leaves the page as old (`page_due`) and sends the project to
  a worker, which makes the shapes, the SVG, its check and the pixels. The window takes a page only when nothing changed since
  (`page_want`); the page of an edit in between is shown, but stays marked as old. A click, an export or a PNG calls `page_ready`,
  which makes the new page at once, so nothing ever uses an old one.
- `lab_app/page_panel.blood` has the tabs, `export_sheet.blood` the sheets for SVG and PNG, `overlay.blood` the names and
  dimension lines of the Top view, `lab_frame.show_pointer` the cross and the arrows of the pointer.
- `testdata/page27.labsetup` was drawn by hand in v0.0.27, with every kind of item. Its SVG is made here byte for byte. The
  same drawing steps done in both windows save the same pages, within 0.00001 mm.
- Texts and simple shapes tell their heights on the page (`data-rows`), so each band of the picture draws only what is in it,
  and a band that did not change keeps its pixels.
- Speed: one item dragged on a page with 500, at 1440x860: 11 to 12 ms for each picture on average, slowest 18 to 35 ms (20 and
  34 before stage 7), measured with `optotable.exe --2d <project> --time-page`.

## How import and library work

- Three workers stand beside the window (`lab_app/jobs.blood`): meshes and pictures, imports and downloads, catalog and
  internet. Each order has a ticket; Cancel raises a number, and work with a lower ticket stops and is not taken.
- `importing.blood` holds the import window and the queue, `wizard_panel.blood` the connector wizard over
  `lab_import/wizard.blood`, `library_menu.blood` the large library, `thumbs.blood` the pictures (kept as files, drawn
  again when a part changes), `part_box.blood` the part box, `catalog_window.blood` and `update.blood` the catalog.
- `lab_frame/drop.blood` takes files dropped from Explorer.
- `lab_core.Parts.clouds` keeps up to 600 points of each mesh: enough for the outline on the 2D page.

## How CAD parts work

- `lab_step` reads the text of a STEP file into a table (`part21.blood`), builds placements, curves and surfaces from it
  (`load.blood`, `curve.blood`, `surface.blood`), cuts each face in its own flat coordinates (`cut.blood`, `face.blood`) and
  joins the faces to coloured solids with the assembly tree applied (`model.blood`). It touches no files.
- Every edge is cut into points once, and both faces use these points, so a solid has no gaps. The side test works on whole
  numbers, so it cannot be wrong by rounding. Seams, poles and closed surfaces are handled in `face.blood`.
- A piece differs from the true shape by at most 0.05 mm and 0.1 rad. Above 150 000 triangles the file is cut again with
  0.2, 0.3 and 0.5 rad. A face that cannot be cut is named in the report, and `optotable-cli convert` then ends with code 1.
- `lab_step/convert.blood` turns the part upright and merges the faces of one look. `lab_geom/lod.blood` makes the levels of detail
  (all, a quarter and a twentieth of the triangles), and `lab_import` stores the file as `meshes/<BLAKE3 of its bytes>.glb`, as LabSetup does.
  LabSetup v0.0.27 opens these files.
- `lab_app/shelf.blood` takes the definitions and meshes out of a project file. A worker beside the window checks and reads
  them; the parts appear when they are ready. A missing or damaged mesh is told by name.
- `lab_render` keeps every level of a CAD part (`Cast`) and draws the finest one that has no more triangles than the square
  of its size on the page has pixels, and a quarter of that in motion. Triangles are sorted by strips of the picture first.

### Checked against step2glb

`scripts/compare_glb.py` converts vendor files with both programs at the same settings and compares them. The files stay
outside this repository. Each cell: ours / step2glb, lengths in mm. "Seconds" is the whole program. 2026-12-30:

| File | Faces | Skipped | Triangles | Box differs | Area | Volume | Open edges | Flipped | Colours | Seconds | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CEL | 32 / 32 | 0 / 0 | 1940 / 3836 | 0.0000 | 46593.0 / 46594.8 (-0.004 %) | 637989.9 / 638004.4 (-0.002 %) | 0 / 0 | 0.00 mm2, 0 | 0 / 0 | 0.04 / 0.08 | ok |
| CES | 32 / 32 | 0 / 0 | 1940 / 3836 | 0.0000 | 46794.0 / 46795.9 (-0.004 %) | 636509.5 / 636522.1 (-0.002 %) | 0 / 0 | 0.00 mm2, 0 | 0 / 0 | 0.04 / 0.08 | ok |
| CEX_CEF | 38 / 38 | 0 / 0 | 2696 / 5348 | 0.0000 | 107634.2 / 107638.1 (-0.004 %) | 2060619.6 / 2060669.9 (-0.002 %) | 0 / 0 | 0.00 mm2, 0 | 0 / 0 | 0.04 / 0.10 | ok |
| ILA | 60 / 60 | 0 / 0 | 3516 / 6908 | 0.0000 | 177600.7 / 177605.4 (-0.003 %) | 4229486.3 / 4229547.0 (-0.001 %) | 0 / 0 | 0.00 mm2, 0 | 0 / 0 | 0.04 / 0.09 | ok |
| LDL_compact | 32 / 32 | 0 / 0 | 1940 / 3836 | 0.0000 | 46700.7 / 46702.6 (-0.004 %) | 640213.8 / 640228.2 (-0.002 %) | 0 / 0 | 0.00 mm2, 0 | 0 / 0 | 0.03 / 0.06 | ok |
| LDL_older | 40 / 40 | 0 / 0 | 2948 / 5852 | 0.0000 | 57086.1 / 57088.5 (-0.004 %) | 874458.4 / 874480.9 (-0.003 %) | 0 / 0 | 0.00 mm2, 0 | 0 / 0 | 0.03 / 0.10 | ok |
| LDX_LDF | 38 / 38 | 0 / 0 | 2696 / 5348 | 0.0000 | 107634.2 / 107638.1 (-0.004 %) | 2060619.6 / 2060669.9 (-0.002 %) | 0 / 0 | 0.00 mm2, 0 | 0 / 0 | 0.04 / 0.07 | ok |
| MFE | 18 / 18 | 0 / 0 | 1036 / 2044 | 0.0000 | 481402.9 / 481403.1 (-0.000 %) | 14699275.6 / 14699272.5 (+0.000 %) | 0 / 0 | 0.00 mm2, 0 | 0 / 0 | 0.04 / 0.05 | ok |
| MGPA | 26 / 26 | 0 / 0 | 2044 / 4060 | 0.0000 | 203237.6 / 203238.5 (-0.000 %) | 4813135.7 / 4813147.7 (-0.000 %) | 0 / 0 | 0.00 mm2, 0 | 0 / 0 | 0.03 / 0.07 | ok |
| MOA_L | 48 / 48 | 0 / 0 | 2492 / 4876 | 0.0000 | 125179.6 / 125184.3 (-0.004 %) | 2488937.2 / 2489014.2 (-0.003 %) | 0 / 0 | 0.00 mm2, 0 | 0 / 0 | 0.03 / 0.08 | ok |
| MSA003 | 60 / 60 | 0 / 0 | 3516 / 6908 | 0.0000 | 177600.7 / 177605.4 (-0.003 %) | 4229486.3 / 4229547.0 (-0.001 %) | 0 / 0 | 0.00 mm2, 0 | 0 / 0 | 0.04 / 0.09 | ok |
| MSHG | 60 / 60 | 0 / 0 | 3516 / 6908 | 0.0000 | 291649.8 / 291654.4 (-0.002 %) | 8235331.2 / 8235392.0 (-0.001 %) | 0 / 0 | 0.00 mm2, 0 | 0 / 0 | 0.04 / 0.10 | ok |
| MSL | 50 / 50 | 0 / 0 | 2988 / 5884 | 0.0000 | 177088.7 / 177093.3 (-0.003 %) | 4233547.1 / 4233610.8 (-0.002 %) | 0 / 0 | 0.00 mm2, 0 | 0 / 0 | 0.03 / 0.08 | ok |
| KM100 | 612 / 612 | 0 / 0 | 41468 / 112492 | 0.0092 | 14703.1 / 14704.8 (-0.012 %) | 20649.1 / 20647.8 (+0.006 %) | 0 / 0 | 0.00 mm2, 0 | 6 / 6 | 0.09 / 0.67 | ok |

### Speed

`optotable.exe <project> --time` with ten KM100 mounts (415 000 triangles in all) at 1440x860: 3.4 ms for each picture, slowest
5.4 ms; with the ten filling the view (`--near`) 4.3 ms, and 7.1 ms while one of them is dragged. When the processor runs
slower (warm, on battery) the same pictures took 6.5 and 8.2 ms.
With collisions on, a drag of one part among ten KM100 takes 8.5 ms a picture, slowest 12 ms. The version before stage 3 takes
8.8 ms on the same day, measured with the screen at 59 Hz.
`scripts/make_cad_demo.py` makes such a project.

### Big rooms

`lab_view/big_room.blood` makes LabSetup's made-up big rooms (`big_room.rs`): the same parts at the same places. After an edit
`Scene3.follow` changes only what is different in the 3D scene (`lab_view/scene.blood`); a test compares it with a scene that
is made new. `optotable.exe <project> --time-edit` prints the left numbers; the right ones are LabSetup's own test
`big_room_speed`, built from the v0.0.27 sources. Same PC, release builds, 2026-12-31, milliseconds:

| | 1000 parts | 5000 parts | 10000 parts |
|---|---|---|---|
| A whole edit | 3.1 / 4.2 | 17 / 22 | 36 / 46 |
| A whole undo and redo | 5.9 / 8.9 | 33 / 43 | 68 / 93 |
| The 2D page as text | 2.6 / 5.5 | 47 / 60 | 163 / 221 |
| The 2D page as a picture | 10 / 12.8 | 42 / 75 | 77 / 150 |
| A whole edit with the 2D page open | 9.3 / 25 | 16 / 34 | 33 / 78 |
| Until the new 2D page is there | 18 / - | 121 / - | 343 / - |
| One step of a drag | 0.1 / - | 0.1 / - | 0.1 / - |

With more than 1000 parts both programs make the page beside the window. LabSetup's test does not measure how long its new page
takes. A click on the page before the new one is there waits for it, and so does each zoom or drag on the page itself:
at 10000 parts about a quarter of a second (text and picture). In 3D the page waits until it is shown.
In the window (`--time`, 1440x860) a picture of the turning room takes 8, 11 and 10 ms, slowest 13, 24 and 21. Opening a room of 10000 parts builds the scene in 0.6 s and its beams in 0.3 s.

Drags in the demo on the same day: a part 7.7 ms, a wall 13.0 ms, a part in the split view 11.0 ms on average; the slowest
of 381 pictures 21, 13 and 17 ms.

### On the NVIDIA card

`lab_cuda` draws the same picture on an NVIDIA card; its README tells how. `optotable --time-card [PROJECT] [--near]` (or `--room-1000`, `--room-10000`,
started in this folder) draws with both and prints times and differences. Measured 2026-12-31 on the RTX 4050 Laptop and the i5-12450H of this PC, on
mains, plan "High performance", card at 50 °C; the processor ran at about half its clock, as in most measurements above. A
whole picture in ms, middle value / 95 % under; for the card with sending what changed and copying the picture back.

| Four looks | 1440x860: processor | card | 1920x1080: processor | card | 3840x2160: processor | card |
|---|---|---|---|---|---|---|
| Demo, turned | 31.0 / 38.5 | 3.2 / 3.7 | 48.5 / 55.9 | 6.1 / 6.5 | 204.4 / 204.9 | 19.1 / 20.5 |
| Demo, a part dragged | 31.8 / 33.3 | 3.4 / 4.2 | 48.8 / 53.1 | 5.7 / 6.5 | 202.8 / 210.8 | 19.1 / 21.5 |
| Demo, split view | 32.0 / 34.1 | 3.5 / 4.4 | 54.9 / 57.5 | 6.2 / 7.3 | 208.4 / 219.3 | 24.2 / 26.3 |
| 10 KM100, far, turned | 35.1 / 39.2 | 3.3 / 3.8 | 62.1 / 67.1 | 6.0 / 23.2 | 219.8 / 226.3 | 19.3 / 20.8 |
| 10 KM100, far, a part dragged | 41.4 / 57.0 | 4.8 / 6.2 | 53.9 / 61.5 | 5.7 / 6.9 | 216.2 / 230.9 | 19.7 / 21.5 |
| 10 KM100, far, split view | 37.4 / 40.8 | 4.1 / 4.8 | 61.3 / 67.8 | 5.9 / 6.6 | 243.6 / 250.9 | 24.4 / 26.6 |
| 10 KM100, filling the view, turned | 34.8 / 37.0 | 3.3 / 4.0 | 59.2 / 61.5 | 6.1 / 6.7 | 211.0 / 211.0 | 20.4 / 21.1 |
| 10 KM100, filling the view, a part dragged | 37.9 / 41.2 | 4.4 / 5.2 | 57.4 / 64.9 | 6.2 / 7.3 | 234.9 / 250.8 | 21.0 / 22.1 |
| 10 KM100, filling the view, split view | 38.7 / 44.4 | 3.6 / 4.1 | 61.5 / 68.3 | 5.7 / 6.8 | 249.9 / 254.6 | 25.1 / 27.6 |
| Room, 1000 parts, turned | 40.9 / 44.7 | 4.3 / 4.8 | 83.2 / 98.1 | 8.9 / 10.9 | 258.5 / 274.7 | 26.2 / 27.7 |
| Room, 1000 parts, a part dragged | 44.8 / 53.0 | 4.6 / 5.2 | 91.8 / 96.0 | 7.5 / 8.3 | 266.8 / 275.4 | 27.0 / 28.5 |
| Room, 1000 parts, split view | 39.1 / 41.2 | 3.5 / 4.5 | 74.2 / 77.0 | 6.7 / 7.6 | 232.1 / 233.0 | 28.3 / 31.2 |
| Room, 10000 parts, turned | 51.8 / 56.6 | 5.5 / 5.9 | 87.8 / 97.7 | 10.1 / 11.4 | 295.1 / 329.6 | 35.6 / 40.2 |
| Room, 10000 parts, a part dragged | 69.9 / 80.9 | 17.3 / 19.6 | 104.2 / 110.6 | 21.9 / 25.0 | 327.0 / 327.9 | 48.0 / 51.3 |
| Room, 10000 parts, split view | 40.4 / 47.7 | 4.0 / 4.7 | 74.7 / 86.6 | 8.4 / 9.7 | 272.7 / 274.9 | 32.1 / 35.8 |

| One look | 1440x860: processor | card | 1920x1080: processor | card | 3840x2160: processor | card |
|---|---|---|---|---|---|---|
| Demo, turned | 12.0 / 12.9 | 2.0 / 2.6 | 23.5 / 26.2 | 2.9 / 3.6 | 86.7 / 95.0 | 11.1 / 12.7 |
| Demo, a part dragged | 13.8 / 16.1 | 2.4 / 3.0 | 21.7 / 24.5 | 3.2 / 4.4 | 85.7 / 91.2 | 11.3 / 12.4 |
| Demo, split view | 20.6 / 22.8 | 3.0 / 3.9 | 30.7 / 33.2 | 5.6 / 6.5 | 119.0 / 133.9 | 14.8 / 17.4 |
| 10 KM100, far, turned | 14.8 / 18.1 | 1.9 / 2.2 | 23.0 / 26.2 | 4.0 / 4.8 | 89.2 / 100.0 | 10.6 / 12.0 |
| 10 KM100, far, a part dragged | 16.1 / 18.5 | 3.0 / 4.3 | 22.9 / 25.3 | 5.3 / 6.1 | 93.8 / 100.9 | 11.8 / 13.3 |
| 10 KM100, far, split view | 22.8 / 24.4 | 3.1 / 4.0 | 34.6 / 38.0 | 5.6 / 6.5 | 135.1 / 150.0 | 14.9 / 17.1 |
| 10 KM100, filling the view, turned | 19.2 / 21.6 | 1.8 / 2.5 | 28.3 / 30.5 | 3.7 / 4.5 | 138.8 / 158.5 | 11.0 / 12.2 |
| 10 KM100, filling the view, a part dragged | 23.1 / 26.3 | 2.8 / 3.9 | 30.5 / 33.9 | 5.5 / 6.5 | 118.6 / 119.8 | 11.9 / 13.4 |
| 10 KM100, filling the view, split view | 26.1 / 29.3 | 2.7 / 3.4 | 40.1 / 44.1 | 5.3 / 6.6 | 159.5 / 169.7 | 14.7 / 16.0 |
| Room, 1000 parts, turned | 23.1 / 24.9 | 2.0 / 3.2 | 44.2 / 48.5 | 3.6 / 4.4 | 169.2 / 178.1 | 13.0 / 14.4 |
| Room, 1000 parts, a part dragged | 27.7 / 33.1 | 2.6 / 3.5 | 45.4 / 49.0 | 4.2 / 4.9 | 159.4 / 177.0 | 13.9 / 15.4 |
| Room, 1000 parts, split view | 22.4 / 25.8 | 2.9 / 3.6 | 41.8 / 46.4 | 4.9 / 6.2 | 145.8 / 147.3 | 16.1 / 18.8 |
| Room, 10000 parts, turned | 25.9 / 27.0 | 2.7 / 3.6 | 42.9 / 49.0 | 4.0 / 4.4 | 171.1 / 191.2 | 14.2 / 15.9 |
| Room, 10000 parts, a part dragged | 43.5 / 49.3 | 16.7 / 19.6 | 64.7 / 71.3 | 17.0 / 27.8 | 181.5 / 190.2 | 27.3 / 30.6 |
| Room, 10000 parts, split view | 22.5 / 25.3 | 3.1 / 3.9 | 39.5 / 51.0 | 4.5 / 5.8 | 147.9 / 154.5 | 17.4 / 21.7 |

- **All pictures were equal, pixel for pixel**, in these runs and in the tests (sizes from 1x1 to 1439x861, 90 views of the demo from
  inside and outside with every tool, selection and outline, and five other projects).
- **Automatic takes the card whenever it can be opened.** It was faster in every scene and size that was tried: 2 to 14 times. Even
  against a processor at its full clock (3.6 ms for the quick picture at 1440x860) the card needs less (2.0 ms).
- While things move, the card draws with four looks and all pixels as long as a picture stays under 6 ms. After two slower ones in a row it
  goes on with one look until things stand still, and then `next_fine` takes fewer pixels, as for the processor (`Painters.took`).
- New pictures a second on the screen were not measured with the card: PresentMon recorded no program at all that day, also not the older build. We
  expect no more than before, because the toolkit and the Intel chip set the number (see below). In the window (`--time`, 1440x860) it takes
  11.2 ms from one turn to the next with the card and 12.2 with the processor; the picture itself takes 1.7 and 7.1 ms, and the
  processor's one is coarser.
- A worker starts the card after the first picture, so the window is not later. That takes 0.09 to 0.17 s, and once 1 s, when
  the driver sees the code for the first time. Until then, and after any fault, the processor draws; no picture is left out.
- **Power.** An open card stays awake at 2.8 W (state P8). So it is given back one minute after the last new picture and taken again with
  the next one. Whether it then sleeps depends on the other programs of the PC; asking for its power wakes it.
- Memory, ten KM100 in a window that fills 2560x1440: the program has 395 MB with the card and 287 without; on the card it takes 77 MB for the demo
  at 1440x860. Not moving, the program still uses no processor time.
- A dragged part in a room of 10000 parts costs 14 ms more: the shadows of all parts are made again.

### Without an NVIDIA card

*Settings > Graphics > Processor*, against the card, 2026-12-31, on mains: how many new pictures a second PresentMon saw on the screen while the 3D view was turned
with 250 pointer moves a second for 5 seconds. i5-12450H (8 cores); the Intel chip shows the window in both cases. The person at the PC was working at the same time, so
the numbers of single runs differ. A 60 Hz screen cannot show more than 60.

| Laptop screen, 60 Hz | Demo, 34 parts: processor | card | 9 tables, 306 parts: processor | card |
|---|---|---|---|---|
| Window 1440x860 | 58, 44, 60, 52 | 51 | 48, 42, 54, 53 | 30, 47 |
| Window 1920x1032 | 56 | 40 | 37 | 32 |

- **The card does not turn the view more often** than this processor, because the toolkit and the Intel chip set the number (see below), not the drawing. It gives
  finer edges while the view turns. In these single runs it was even a little behind; the runs differ too much to call that a rule.
- **Larger windows:** 1440x2489 on an upright 59 Hz screen (as many points as 2560x1400) gave 30 with the processor. A later run there with other work on the PC gave 3, so
  this size is not settled. 2560x1400 itself was not measured.
- **Corrected the same evening:** the first card numbers here were wrong. Windows had not loaded the NVIDIA driver, so the processor drew those pictures too. The ones above
  were made after it was loaded; the status bar named the card.
- **This is a fast processor.** A laptop with 4 older cores will be slower; how much was not measured.
- **The Rust version on the Intel chip could not be compared.** It does not turn when pointer moves are sent to its window from outside, and the real pointer was in use. It draws all the
  time, also when nothing moves: 44 to 55 pictures a second at 1440x860, with a coarse 3D view. That is not the same measurement.

### How a picture reaches the screen

Each turn of the window's loop takes the newest pointer position, draws one picture, builds the window and
presents it once. Nothing is presented twice and nothing waits in a queue. What decides how often a new picture is shown is
the graphics chip: the toolkit lets only one frame wait (`win/d3d12_win.c:50`), so the next one starts when this frame is
painted and Windows has put it on the screen. On this PC (Intel UHD Graphics, window filling 1920x1080) Windows needs 8 ms of the
chip for that, and one layer of plain colour over the whole window costs 3.6 ms. The window had one such layer, and
two more under the picture, which nobody saw. Now `State.backs` gives the window's colour only where it is seen and, 2 points under their neighbours,
where areas meet; the shadow of the paper is made once, as four strips (`paper_shadow`). A half of the picture with names on it
(Top view) keeps a solid ground, because the toolkit draws sharp words only there (`State.words_on`).

Dragged with the pointer, 250 moves a second, 2026-12-31, screen at 144 Hz (one refresh is 6.9 ms), before / after:

| | Orbit | Part | Split view | 2D page, 500 items |
|---|---|---|---|---|
| New pictures a second | 36 / 48 | 36 / 48 | 36 / 48 | 36 / 47 |
| Between two pictures, 95 % under (ms) | 34.7 / 20.9 | 34.7 / 20.9 | 34.7 / 20.9 | 34.7 / 20.9 |
| Longest (ms) | 34.8 / 21.6 | 35.1 / 21.4 | 34.8 / 27.8 | 34.8 / 22.2, see below |
| From the pointer to the screen (ms) | 68 / 54 | 68 / 53 | 71 / 54 | 74 / 54 |
| The chip's work for one window (ms) | 14.2 / 7.3 | 14.5 / 7.7 | 13.8 / 7.7 | 15.5 / 7.5 |
| Our drawing (ms) | 7.9 / 8.0 | 8.0 / 8.5 | 8.4 / 8.4 | 7.8 / 7.9 |

- The chip's work and Windows' 8 ms together were 22 to 24 ms and are now 15 to 16 ms. At 59 Hz a refresh is 16.9 ms, so
  a new picture should be ready for each one. **That is worked out, not measured**: no 59 Hz screen was connected that day, and a larger
  screen has more points to paint. `python scripts/screen_speed.py PRESENTMON LAB_APP PAGE` measures it on any screen.
- At 144 Hz more is not possible with this toolkit on this chip: 15 ms are more than two refreshes (13.9 ms), so each picture stays for three.
  It always asks Windows for a see-through surface (`win/shell_win.c:3115`, `win/d3d12_win.c:1406`), which
  costs one more pass and is always put together by Windows; it lets one frame wait (`d3d12_win.c:50`, `:1432`); and it takes the chip that
  uses the least power (`d3d12_win.c:580`), also when a faster one is there.
- In some drags on the 2D page one pause of 0.2 to 0.3 s was seen, before and after this change, once in several runs. Its cause is not known.
- **The Beam profile panel** costs the chip 1 ms for each window (7.3 in place of 6.2 ms; split view 7.7 and 7.0): about 0.3 ms for the
  panel itself, 0.3 for its words and buttons, 0.15 for the chart and 0.1 for the yellow lines in the 3D view. The chart is
  not made again while something moves (0 times in 190 pictures). Two measurements of the new pictures a second, both of 2026-12-31 on
  the same 144 Hz screen, do not agree:

  | Panel open / closed | Orbit | Part drag | Split view |
  |---|---|---|---|
  | Code Builder | 48.0 / 48.0 | 48.0 / 48.0 | 48.0 / 48.0 |
  | Code Analyst | 44.8 / 47.9 | 46.2 / 47.8 | 39.1 / 46.8 |

  The cause of the difference between the two is not known. In a third run another program read the whole screen all the time;
  that gave 43.5 / 45.7 for orbit and 39.0 / 41.8 for split view. It does not explain the second measurement, in which no such program was found.
  Nothing was changed in the panel.
- If Windows resets the graphics driver, the picture is missing until the next change; the desktop's own backdrop then shows there.
- Not moving, the program uses no processor time (0 ms in 6 s, before and after) and the same memory (264 and 262 MB).

## Packages for Windows

`scripts/package_windows.ps1` makes `OptoTable-VERSION.msi` and `OptoTable-vVERSION-windows-x64.zip`; `scripts/check_windows_package.ps1` checks them without
installing anything.

- **The installer takes the place of the Rust version.** It has the same UpgradeCode and scope. Windows removes the older version first, with its folder
  `Program Files\LabSetup`, its Start menu entry and its `PATH` entry, and then puts OptoTable into `Program Files\OptoTable`. The other way round Windows refuses:
  to go back, the user removes 0.1.0 and installs v0.0.27.
- **Updates.** The program fetches a newer installer itself only when `installed-by-msi.txt` lies beside it, which only the installer puts there. It takes
  `https` only, only from the releases of this repository, and only with the size and the SHA-256 that GitHub tells. All other copies open the page.
- **The processor must have AVX2** (`BLOOD_CPU=x86-64-v3`, Blood's own default and the same as on Linux). Reasons: without an NVIDIA card the processor
  draws the 3D view, and that is the slowest thing that OptoTable does; and the same instructions on Windows and Linux give the same numbers to the last digit. The cost:
  Pentium, Celeron and Atom processors, some until 2020, cannot run it, although they could run the Rust version. `lab_pipe/old_processor.c` tells their
  users so. It is C, because Blood's own start uses AVX before `main`; `scripts/check_old_processor.py` proves that the message comes. **The installer
  itself does not check the processor.**
- **`vcruntime140.dll` is in the packages.** Blood's programs need it, and a new Windows does not have it.
- **Icon and file properties** are put into the finished programs by the script, because Blood cannot. A program straight from `blood build` has none.
- **No signature.** Windows SmartScreen warns when the installer was downloaded.

## Linux and macOS

One source tree. What differs is in `lab_system`, `lab_pipe`, `lab_frame`, `lab_dialogs` and `lab_cuda`; the rest asks them and does not ask which
system it is, except for key names and the title bar, through `lab_system.here()` and `lab_frame.bar_of`.

| | Windows | Linux | macOS |
|---|---|---|---|
| Title bar | our own | the desktop's, above our menu | the system's three buttons in our menu bar |
| Agents | named pipe | socket in `$XDG_RUNTIME_DIR/labsetup-blood`, else in a folder in `/tmp` with rights 0700 | the same |
| Settings, own parts | `%APPDATA%\LabSetup-Blood` | `~/.config/labsetup-blood`, `~/.local/share/labsetup-blood` | `~/Library/Application Support/LabSetup-Blood` |
| Downloads and previews | `%LOCALAPPDATA%\LabSetup-Blood` | `~/.cache/labsetup-blood` | `~/Library/Caches/LabSetup-Blood` |
| File windows | Windows' own | zenity, else kdialog | the system's own (Blood's code) |
| Dropped files | yes | yes with X11 and XWayland | no |
| NVIDIA card | `nvcuda.dll` | `libcuda.so.1` | not offered |
| Parts of an installed LabSetup | shown | none: LabSetup is a Windows program | none |

`LABSETUP_BLOOD_DATA`, `LABSETUP_BLOOD_CACHE` and `LABSETUP_BLOOD_THEIRS` name other folders on every system.

- **The socket.** Its folder belongs to the user and has the rights 0700, or it is not used. Both sides also ask the system which user is at
  the other end. A socket left by a program that was killed is removed at the next start.
- **The package for Linux** is built on Ubuntu 22.04, so it needs glibc 2.35. `BLOOD_CPU` is `x86-64-v3` (AVX2): Intel Core since
  2013, AMD since 2015. wgpu-native is inside `optotable`, not next to it.
- **macOS from here.** `python scripts/check_macos.py` makes the code of both programs and the example `step_viewer` for macOS, turns it into object files with clang and
  looks for names of Windows or X11 among those it wants from outside. That is as far as it goes without Apple's SDK, which was not
  downloaded. `scripts/package_macos.sh` does the rest on a Mac. `.github/workflows/macos.yml` does it on a rented one; it starts by hand only.
- **Not notarized.** The app has a signature without a name (`codesign -s -`). A Mac that downloaded it warns at the first start; System Settings >
  Privacy & Security > Open Anyway lets it through.

Tested on 2026-12-31 in WSL2, in Ubuntu 22.04, and the package also in a fresh Ubuntu 24.04: with X11 (openbox, WSLg) everything in the
window, with Wayland (WSLg) that it opens and draws. The outputs of the command line (333 files and texts: info, list, validate, bom, SVG, GLB) are
equal to those of Windows, byte for byte. WSL is no desktop: GNOME and KDE, screens with other scales, AMD and Intel graphics drivers and the
NVIDIA driver of a real Linux were not tried.
