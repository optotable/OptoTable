# Function map

Made from the register (`lab_live/features.blood`) by `scripts/gen_register.py`. Do not edit by hand.

335 LabSetup functions: 335 working, 0 planned.

| Area | Working | Planned |
|---|---|---|
| App action: File | 22 | 0 |
| App action: View | 32 | 0 |
| App action: Edit | 12 | 0 |
| App action: Help | 4 | 0 |
| App action: Tools | 9 | 0 |
| App action: Platform | 4 | 0 |
| App action: Room | 3 | 0 |
| Edit command | 26 | 0 |
| Live command: Read | 18 | 0 |
| Live command: Write | 23 | 0 |
| Live command: App | 9 | 0 |
| Live command: View | 5 | 0 |
| Command line | 15 | 0 |
| Module: lab-app | 79 | 0 |
| Module: lab-catalog | 4 | 0 |
| Module: lab-core | 15 | 0 |
| Module: lab-file | 6 | 0 |
| Module: lab-geom | 6 | 0 |
| Module: lab-import | 6 | 0 |
| Module: lab-mates | 4 | 0 |
| Module: lab-optics | 3 | 0 |
| Module: lab-parts | 1 | 0 |
| Module: lab-ui | 1 | 0 |
| Module: lab-viewport | 28 | 0 |

## App action: File

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `file.new` | New Project | Working | `lab_core.default_document() -> Document` |  |
| `file.new_diagram` | New 2D Diagram | Working | `lab_core.new_diagram() -> Document` |  |
| `file.open` | Open… | Working | `lab_file.open(path: str) -> Project` |  |
| `file.open_demo` | Open Demo Project | Working | `lab_core.demo_document() -> Document` |  |
| `file.start_page` | Start Page | Working | `lab_app.start_page(recent: Vec<str>) -> Vec<StartRow>` |  |
| `file.reopen_last` | Reopen Last Project on Start | Working | `lab_app.State.begin(mut s: State, named: str, recover: bool)` |  |
| `file.save` | Save | Working | `lab_file.save(p: Project)` |  |
| `file.save_as` | Save As… | Working | `lab_file.save(p: Project)` |  |
| `file.save_folder` | Save as Folder… | Working | `lab_file.save(p: Project)` |  |
| `file.export_png` | Export PNG… | Working | `lab_app.State.png_picture(mut s: State, wide: u64, high: u64, page: bool) -> Option<image.Image>` |  |
| `file.export_svg` | Export SVG (Top View)… | Working | `lab_draw.top_view_svg(d: lab_core.Document, parts: lab_core.Parts, t: lab_optics.Trace, set: lab_core.PageSettings) -> str` |  |
| `file.export_modes` | Export Quantum Modes (JSON)… | Working | `lab_draw.export_modes(d: lab_core.Document, parts: lab_core.Parts) -> str` |  |
| `file.export_bom` | Export BOM (CSV)… | Working | `lab_draw.bom_csv(rows: [BomRow]) -> str` |  |
| `file.compare` | Compare with… | Working | `lab_draw.compare(d: lab_core.Document, newer: lab_core.Document, parts: lab_core.Parts) -> Diff` |  |
| `import.step` | Import Vendor Part… | Working | `lab_app.take_in(o: Order, tell: /str, f64/ -> bool) -> Arrived` |  |
| `import.url` | Import from URL… | Working | `lab_app.download_step(url: str, folder: str, stop: // -> bool) -> str` |  |
| `catalog.open` | Catalog… | Working | `lab_app.catalog_sheet(s: State, mut v: ui.View<Msg>, t: lab_widgets.Look)` |  |
| `library.import_folder` | Import Folder into Library… | Working | `lab_app.import_folder(mut s: State, path: str)` |  |
| `import.step_insert` | Insert STEP… | Working | `lab_app.insert_steps(mut s: State, paths: Vec<str>, x: f64, y: f64, spread: f64)` |  |
| `agents.connect` | Connect AI Agents | Working | `lab_agent.change_agents(agents: Vec<Agent>, exe: Option<str>) -> Vec<(str, Outcome)>` |  |
| `app.settings` | Settings… | Working | `lab_file.load_settings(path: str) -> Settings` |  |
| `agent.panel` | AI Agent Activity | Working | `lab_app.agent_panel(s: State, mut v: ui.View<Msg>, t: lab_widgets.Look)` |  |

## App action: View

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `view.parts_list` | Parts List… | Working | `lab_draw.bom_rows(d: lab_core.Document, parts: lab_core.Parts) -> Vec<BomRow>` |  |
| `workspace.layout` | 3D Layout | Working | `lab_app.show(mut s: State, page: Shown)` |  |
| `workspace.diagram` | 2D Diagram | Working | `lab_app.show(mut s: State, page: Shown)` |  |
| `view.3d` | 3D view | Working | `lab_render.Camera.orbit_view() -> Camera` |  |
| `view.top` | Top view | Working | `lab_render.Camera.top_view() -> Camera` |  |
| `view.split` | Split view | Working | `lab_app.split_view(mut s: State, on: bool, flat: bool)` |  |
| `view.frame_all` | Frame All | Working | `lab_render.Camera.frame(mut c: Camera, lo: math.DVec3, hi: math.DVec3, size: PageSize)` |  |
| `view.frame_selection` | Frame Selection | Working | `lab_render.Scene.bounds_of(s: Scene, nodes: [u64]) -> (math.DVec3, math.DVec3)` |  |
| `view.isolate` | Isolate Plate | Working | `lab_view.isolate_platform(d: lab_core.Document, id: u64) -> Vec<u64>` |  |
| `view.show_all` | Show All | Working | `lab_view.show_all(mut v: Veil)` |  |
| `library.show_builtin` | Show Built-in Demo Parts | Working | `lab_app.set_show_builtin(mut s: State, on: bool)` |  |
| `library.open` | Open Library | Working | `lab_app.library_panel(c: lab_catalog.Catalog, own: lab_catalog.Own, f: Filter, folded: Vec<str>) -> (Vec<LibraryRow>, str)` |  |
| `library.find` | Find Part | Working | `lab_catalog.Catalog.search(c: Catalog, query: str, limit: u64) -> Vec<str>` |  |
| `view.beams` | Show beams | Working | `lab_app.toggle_beams(mut s: State)` |  |
| `view.beams_recalc` | Recalculate all beams | Working | `lab_view.trace_blocked(d: lab_core.Document, parts: lab_core.Parts, near: Nearby) -> lab_optics.Trace` |  |
| `beam.recalc.path` | Recalculate path | Working | `lab_view.trace_lasers(d: lab_core.Document, parts: lab_core.Parts, near: Nearby, lasers: Option<Vec<u64>>) -> lab_optics.Trace` |  |
| `beam.recalc.laser` | Calculate this laser | Working | `lab_app.State.recalculate(mut s: State, lasers: Option<Vec<u64>>)` |  |
| `view.theme.dark` | Dark Theme | Working | `lab_app.set_theme(mut s: State, mode: lab_widgets.Mode)` |  |
| `view.theme.light` | Light Theme | Working | `lab_app.set_theme(mut s: State, mode: lab_widgets.Mode)` |  |
| `view.theme.contrast` | High Contrast Theme | Working | `lab_app.set_theme(mut s: State, mode: lab_widgets.Mode)` |  |
| `help.shortcuts` | Keyboard Shortcuts | Working | `lab_app.shortcut_rows(s: State) -> Vec<(str, str)>` |  |
| `view.beam_profile` | Beam Profile | Working | `lab_draw.beam_profile(d: lab_core.Document, t: lab_optics.Trace, ports: [lab_optics.Port], way: [u64]) -> Option<PathView>` |  |
| `view.bottom_dock` | Show/Hide Bottom Panel | Working | `lab_app.toggle_bottom_dock(mut s: State)` |  |
| `view.panels_reset` | Reset Panel Layout | Working | `lab_app.reset_panels(mut s: State)` |  |
| `view.preflight` | Setup Preflight | Working | `lab_draw.preflight(d: lab_core.Document, parts: lab_core.Parts, t: lab_optics.Trace, overlaps: [(u64, u64)]) -> Vec<Issue>` |  |
| `palette.open` | Command Palette | Working | `lab_live.search(query: str) -> Vec<Feature>` | app actions only, no parts |
| `view.focus` | Focus Mode | Working | `lab_app.focus_mode(mut s: State, on: bool)` | F11 also fills the screen |
| `view.hide` | Hide/Show | Working | `lab_view.toggle_hidden(hidden: Vec<u64>, ids: Vec<u64>) -> Vec<u64>` |  |
| `view.walls` | Hide Room Walls | Working | `lab_view.hide_walls(mut v: Veil, on: bool)` |  |
| `scene.show_mounts` | Show/Hide Mounts in Scene | Working | `lab_app.scene_rows(d: lab_core.Document, parts: lab_core.Parts, issues: Vec<lab_draw.Issue>, mounts: bool) -> Vec<SceneRow>` |  |
| `view.isolate_selection` | Isolate Selection | Working | `lab_view.isolate_nodes(d: lab_core.Document, ids: Vec<u64>) -> Vec<u64>` |  |
| `view.part_box` | Open Part Box | Working | `lab_app.open_part_box(mut s: State, id: u64)` |  |

## App action: Edit

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `edit.undo` | Undo | Working | `lab_core.History.undo(mut h: History, mut d: Document) -> Option<ChangeSet>` |  |
| `edit.redo` | Redo | Working | `lab_core.History.redo(mut h: History, mut d: Document) -> Option<ChangeSet>` |  |
| `selection.delete` | Delete Selection | Working | `lab_core.remove_nodes_command(d: Document, move ids: Vec<u64>) -> Command` |  |
| `edit.copy` | Copy | Working | `lab_core.copy_nodes(d: Document, ids: Vec<u64>) -> Vec<Node>` |  |
| `edit.cut` | Cut | Working | `lab_core.cut_nodes(d: Document, ids: Vec<u64>) -> Command` |  |
| `edit.paste` | Paste | Working | `lab_core.paste_nodes(d: Document, clip: Vec<Node>) -> Option<(Command, Vec<u64>)>` |  |
| `edit.duplicate` | Duplicate | Working | `lab_core.duplicate_nodes(d: Document, ids: Vec<u64>) -> Option<(Command, Vec<u64>)>` |  |
| `edit.group` | Group | Working | `lab_core.group_nodes(d: Document, ids: Vec<u64>) -> Command` |  |
| `edit.ungroup` | Ungroup | Working | `lab_core.ungroup(group: u64) -> Command` |  |
| `library.save_bundle` | Save Selection as Bundle… | Working | `lab_catalog.save_bundle(d: lab_core.Document, picked: lab_core.Selection, name: str) -> Option<Bundle>` |  |
| `edit.aim_mirror` | Aim Mirror at Target | Working | `lab_optics.aim_mirror(d: lab_core.Document, parts: lab_core.Parts, mirror: u64, target: AimTarget) -> Aim` |  |
| `edit.rotate_90` | Rotate 90° | Working | `lab_mates.nudge(d: lab_core.Document, ids: Vec<u64>, how: Nudge) -> lab_core.Command` |  |

## App action: Help

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `help.changelog` | What's New | Working | `lab_app.changelog(library: str) -> Page` |  |
| `help.about` | About & Licenses | Working | `lab_app.about_rows(s: State) -> Vec<(str, str)>` |  |
| `app.check_updates` | Check for Updates | Working | `lab_app.newer_release(json: str, current: str) -> Option<Release>` |  |
| `app.auto_updates` | Automatic Update Checks | Working | `lab_app.State.first_steps(mut s: State)` |  |

## App action: Tools

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `tool.select` | Select Tool | Working | `lab_app.select(mut s: State, id: u64)` |  |
| `tool.move` | Move Tool | Working | `lab_mates.Drag.update(g: Drag, d: lab_core.Document, parts: lab_core.Parts, ray: Ray, shift: bool, ctrl: bool) -> Option<lab_core.Command>` |  |
| `tool.rotate` | Rotate Tool | Working | `lab_mates.turn_node(d: lab_core.Document, parts: lab_core.Parts, id: u64, angle: f64) -> Option<lab_core.Command>` |  |
| `tool.measure` | Measure Tool | Working | `lab_view.measure_point(s: Scene3, d: lab_core.Document, c: lab_render.Camera, size: lab_render.PageSize, at: math.DVec2) -> Option<math.DVec3>` |  |
| `tool.beam_camera` | Beam Camera | Working | `lab_draw.beam_camera(t: lab_optics.Trace, at: math.DVec3) -> Option<Spot>` |  |
| `tool.constrain` | Constrain | Working | `lab_mates.constrain(d: lab_core.Document, id: u64, parent: lab_core.Parent, move constraints: Vec<lab_core.Constraint>) -> Option<lab_core.Command>` |  |
| `tool.rotate_left` | Rotate −15° | Working | `lab_mates.nudge(d: lab_core.Document, ids: Vec<u64>, how: Nudge) -> lab_core.Command` |  |
| `tool.rotate_right` | Rotate +15° | Working | `lab_mates.nudge(d: lab_core.Document, ids: Vec<u64>, how: Nudge) -> lab_core.Command` |  |
| `tool.ground` | Ground | Working | `lab_app.toggle_lock(mut s: State)` |  |

## App action: Platform

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `platform.zone.add_rect` | Add Rectangular Zone | Working | `lab_app.start_zone(mut s: State, round: bool)` |  |
| `platform.zone.add_circle` | Add Circular Zone | Working | `lab_app.start_zone(mut s: State, round: bool)` |  |
| `platform.import_dxf` | Import Platform Outline (DXF)… | Working | `lab_draw.outline_from_dxf(text: str) -> DxfOutline` |  |
| `platform.delete` | Delete Platform | Working | `lab_app.delete_table(mut s: State)` |  |

## App action: Room

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `room.walls` | Add or Remove Room | Working | `lab_core.toggle_walls(d: Document) -> Command` |  |
| `room.door.add` | Add Door | Working | `lab_core.add_door(d: Document) -> Change` |  |
| `room.window.add` | Add Window | Working | `lab_core.add_window(d: Document) -> Change` |  |

## Edit command

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `command.add_node` | Add node | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.remove_nodes` | Remove nodes | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.restore_nodes` | Restore nodes | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.place_assembly` | Place assembly | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.set_placement` | Set placement | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.rename` | Rename | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.set_attach` | Set attach | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.set_params` | Set params | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.set_locked` | Set locked | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.set_note` | Set note | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.set_symbol2d` | Set symbol2d | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.set_select_lock` | Set select lock | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.add_platform` | Add platform | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.remove_platform` | Remove platform | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.restore_platform` | Restore platform | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.update_platform` | Update platform | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.set_room` | Set room | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.set_svg_export` | Set svg export | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.set_beam_pins` | Set beam pins | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.add_group` | Add group | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.remove_group` | Remove group | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.restore_group` | Restore group | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.set_group_members` | Set group members | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.restore_group_members` | Restore group members | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.rename_group` | Rename group | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |
| `command.batch` | Batch | Working | `lab_core.apply(mut d: Document, move command: Command) -> Applied` |  |

## Live command: Read

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `live.status` | the open project and its doc token (pass it as doc on writes); beams_out_of_date lists the lasers to recalculate | Working | `lab_agent.status_json(x: Desk) -> str` |  |
| `live.list` | parts with ids, names, parents and poses | Working | `lab_agent.list_nodes(x: Desk, platform: Option<u64>) -> str` |  |
| `live.platforms` | breadboards and tables with their ids | Working | `lab_agent.list_platforms(x: Desk) -> str` |  |
| `live.holes` | the hole grid of a platform (labels like C14) | Working | `lab_agent.list_holes(x: Desk, platform: u64) -> str` |  |
| `live.part` | one catalog part: size, connectors, parameters | Working | `lab_agent.describe_part(x: Desk, id: str) -> str` |  |
| `live.catalog` | parts in the library | Working | `lab_agent.search_parts(x: Desk, search: str, limit: u64) -> str` |  |
| `live.features` | a placed part's named features (faces, axes) for constrain | Working | `lab_agent.list_features(x: Desk, node: u64) -> str` |  |
| `live.beams` | beam pieces of the last calculation, each with its laser (source) and out_of_date: true when the setup changed since (then recalculate-beams) | Working | `lab_agent.list_beams(x: Desk) -> str` |  |
| `live.bundles` | saved library bundles (name, group, parts) | Working | `lab_agent.list_bundles(x: Desk) -> str` |  |
| `live.snapshot` | render the 3D view to a PNG | Working | `lab_app.State.agent_line(mut s: State, ticket: u64, line: str, now: u64)` |  |
| `live.beam-paths` | every beam path as a tree that branches at each splitter (T/R, p/s, power %, length); each end has a path key | Working | `lab_agent.list_beam_paths(x: Desk) -> str` |  |
| `live.beam-profile` | one path's beam: radius samples [z,w] along it, waists (w0, zR), each optic's aperture fill, power and polarization steps, other splitter outputs | Working | `lab_agent.read_beam_profile(x: Desk, path: Option<str>, node: Option<u64>, samples: u64) -> str` |  |
| `live.beam-at` | the beam at a point (within 2 mm) or z mm along a path: 1/e2 diameter, power share of the source, height, curvature, pass | Working | `lab_agent.read_beam_at(x: Desk, point: Option<math.DVec3>, path: Option<str>, z: Option<f64>) -> str` |  |
| `live.beam-pins` | the Beam Camera pins with the beam at each | Working | `lab_agent.list_beam_pins(x: Desk) -> str` |  |
| `live.measure` | distance between two parts' origins (as the Measure tool snaps) or room points: distance, dx, dy, dz | Working | `lab_agent.measure_between(a: math.DVec3, b: math.DVec3) -> str` |  |
| `live.presets` | table and breadboard presets for platform-add | Working | `lab_agent.list_presets() -> str` |  |
| `live.symbols` | the 2D Diagram symbols that set-symbol takes; list shows each part's current choice as symbol_2d | Working | `lab_agent.list_symbols() -> str` |  |
| `live.problems` | the Problems panel rows (mesh collisions, blocked/clipped beams, ...): kind, label, severity problem/note, message, nodes | Working | `lab_agent.list_problems(d: lab_core.Document, rows: [lab_draw.Issue], note: str, kind: Option<str>, node: Option<u64>) -> str` |  |

## Live command: Write

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `live.place` | add a part: in a platform hole (platform+hole), off-grid on a platform (platform + position [x,y] platform mm, on its top), on another part's connector (on+conn+parent_conn), or free in the room (position [x,y,z]) | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.stack` | post holder + post + mount (+ optic) in one step, at a beam height | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.place-bundle` | a saved bundle, its first part on the hole as when dropped, turned about the hole | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.constrain` | attach a part with constraints between its features and another's (read features first) | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.move` | set a free part's position and/or rotation (an attached part: detach it first); position is in the part's parent frame: platform mm (z from the top) for platform parts, room mm for room parts | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.set-params` | change a part's parameters | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.rename` | rename a part | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.note` | set a part's note | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.set-symbol` | choose a part's symbol in the 2D Diagram (a name from symbols), None to leave the part out of the diagram, or Auto to let LabSetup pick it | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.remove` | delete parts | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.detach` | free an attached part (hole, platform, mate, constraints) into the room where it stands, so move works on it | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.aim-mirror` | turn a mirror so its reflected beam hits a part, table hole, or world point | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.pin-add` | add a Beam Camera pin on a beam (up to 8) | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.pin-remove` | delete a Beam Camera pin | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.pin-rename` | rename a Beam Camera pin | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.zone-add` | a zone without holes on a platform, platform-local mm (default: 100 x 100 or r 50 at the centre) | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.zone-edit` | move, resize or rename a zone (numbers as in platforms) | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.zone-remove` | delete a zone (later zones move up one number) | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.room-set` | room size (a centred rectangle) and wall height and thickness, in one step | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.room-walls` | add (true) or remove (false) the room's floor and walls | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.platform-add` | add a table or breadboard from a preset (see presets), at a room position or on another platform | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `live.undo` | undo the last step | Working | `lab_app.State.agent_tick(mut s: State, now: u64)` |  |
| `live.redo` | redo the last undone step | Working | `lab_app.State.agent_tick(mut s: State, now: u64)` |  |

## Live command: App

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `live.book` | catalog rows: vendor, part, name, has_step, in_library, listed | Working | `lab_app.State.agent_line(mut s: State, ticket: u64, line: str, now: u64)` |  |
| `live.book-list` | the download list and the Download & import progress | Working | `lab_app.State.agent_line(mut s: State, ticket: u64, line: str, now: u64)` |  |
| `live.book-add` | put parts with a STEP file on the download list | Working | `lab_app.State.agent_line(mut s: State, ticket: u64, line: str, now: u64)` |  |
| `live.book-remove` | take parts off the download list | Working | `lab_app.State.agent_line(mut s: State, ticket: u64, line: str, now: u64)` |  |
| `live.book-import` | Download & import the list, as in the Catalog window; returns at once, poll book-list | Working | `lab_app.State.agent_line(mut s: State, ticket: u64, line: str, now: u64)` |  |
| `live.reload` | re-read catalog files and the part library, then recompute the beam | Working | `lab_app.State.agent_line(mut s: State, ticket: u64, line: str, now: u64)` |  |
| `live.file` | ask the user to allow a File action (they get Allow / Deny in LabSetup, then pick the file); returns at once, poll file-status | Working | `lab_app.State.agent_line(mut s: State, ticket: u64, line: str, now: u64)` |  |
| `live.file-status` | the last file request: asking, running or done; refused when the user denied it or did not answer | Working | `lab_app.State.agent_line(mut s: State, ticket: u64, line: str, now: u64)` |  |
| `live.check` | the Problems panel's Check again: check the setup anew, show the Problems tab, answer as problems | Working | `lab_app.State.agent_line(mut s: State, ticket: u64, line: str, now: u64)` |  |

## Live command: View

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `live.set-view` | switch the view: 3D, Top, Split, or the 2D Diagram | Working | `lab_app.State.agent_line(mut s: State, ticket: u64, line: str, now: u64)` |  |
| `live.frame` | move the camera to fit a part, a platform or everything (the selection stays) | Working | `lab_app.State.agent_line(mut s: State, ticket: u64, line: str, now: u64)` |  |
| `live.select` | select parts as a click would (this replaces the user's selection); stack: the whole stack of one part | Working | `lab_app.State.agent_line(mut s: State, ticket: u64, line: str, now: u64)` |  |
| `live.show-path` | open the Beam profile dock on a path and outline that path in yellow in the view, to show the user | Working | `lab_app.State.agent_line(mut s: State, ticket: u64, line: str, now: u64)` |  |
| `live.recalculate-beams` | calculate the beams anew (all, one laser, or the lasers through a part); beams never follow an edit by themselves, so do this after edits and before reading beams; answers with the lasers done and those still out of date | Working | `lab_app.State.agent_line(mut s: State, ticket: u64, line: str, now: u64)` |  |

## Command line

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `cli.help` | labsetup-cli --help | Working | `lab_cli.usage() -> str` |  |
| `cli.version` | labsetup-cli --version | Working | `lab_cli.usage() -> str` |  |
| `cli.info` | labsetup-cli info | Working | `lab_cli.info_text(p: lab_file.Project) -> str` |  |
| `cli.list` | labsetup-cli list | Working | `lab_cli.list_text(d: lab_core.Document, parts: lab_core.Parts) -> str` |  |
| `cli.bom` | labsetup-cli bom | Working | `lab_draw.bom_csv(rows: [BomRow]) -> str` |  |
| `cli.validate` | labsetup-cli validate | Working | `lab_draw.preflight(d: lab_core.Document, parts: lab_core.Parts, t: lab_optics.Trace, overlaps: [(u64, u64)]) -> Vec<Issue>` |  |
| `cli.export-svg` | labsetup-cli export-svg | Working | `lab_draw.top_view_svg(d: lab_core.Document, parts: lab_core.Parts, t: lab_optics.Trace, set: lab_core.PageSettings) -> str` |  |
| `cli.export-modes` | labsetup-cli export-modes | Working | `lab_draw.export_modes(d: lab_core.Document, parts: lab_core.Parts) -> str` |  |
| `cli.diff` | labsetup-cli diff | Working | `lab_draw.compare(d: lab_core.Document, newer: lab_core.Document, parts: lab_core.Parts) -> Diff` |  |
| `cli.catalog` | labsetup-cli catalog | Working | `lab_catalog.Catalog.search(c: Catalog, query: str, limit: u64) -> Vec<str>` |  |
| `cli.live` | labsetup-cli live | Working | `lab_cli.call_window(pid: Option<u64>, line: str) -> str` |  |
| `cli.mcp` | labsetup-cli mcp | Working | `lab_agent.mcp_line(line: str, version: str) -> McpStep` |  |
| `cli.agents install` | labsetup-cli agents install | Working | `lab_agent.change_agents(agents: Vec<Agent>, exe: Option<str>) -> Vec<(str, Outcome)>` |  |
| `cli.agents uninstall` | labsetup-cli agents uninstall | Working | `lab_cli.agents(what: str, exe: str, all: Vec<lab_agent.Agent>) -> Reply` |  |
| `cli.agents status` | labsetup-cli agents status | Working | `lab_agent.agent_states(agents: Vec<Agent>, exe: str) -> Vec<(str, str)>` |  |

## Module: lab-app

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `lab-app/actions` | Every app action the command palette can run | Working | `lab_live.features() -> Vec<Feature>` |  |
| `lab-app/agent` | Live control in the running app | Working | `lab_app.State.agent_line(mut s: State, ticket: u64, line: str, now: u64)` |  |
| `lab-app/agents` | Registers labsetup-cli mcp in the user-level MCP config of each coding-agent CLI found on this PC, so any agent can drive LabSetup without being told where it lives | Working | `lab_agent.change_agents(agents: Vec<Agent>, exe: Option<str>) -> Vec<(str, Outcome)>` |  |
| `lab-app/aim` | Aim Mirror | Working | `lab_optics.aim_mirror(d: lab_core.Document, parts: lab_core.Parts, mirror: u64, target: AimTarget) -> Aim` |  |
| `lab-app/app_state` | UI-thread application state | Working | `lab_app.State.new(move doc: lab_core.Document, move parts: lab_core.Parts) -> State` |  |
| `lab-app/beam_camera` | Beam Camera | Working | `lab_draw.beam_camera(t: lab_optics.Trace, at: math.DVec3) -> Option<Spot>` |  |
| `lab-app/beam_camera_ui` | The Beam Camera panel | Working | `lab_app.beam_camera_panel(s: State, mut v: ui.View<Msg>, t: lab_widgets.Look)` |  |
| `lab-app/beam_paths` | Beam paths for the Beam profile dock | Working | `lab_draw.beam_paths(t: lab_optics.Trace) -> Vec<Vec<u64>>` |  |
| `lab-app/beams` | Laser beams in the app | Working | `lab_view.trace_blocked(d: lab_core.Document, parts: lab_core.Parts, near: Nearby) -> lab_optics.Trace` |  |
| `lab-app/big_room_speed` | What one edit costs the window in a large made-up room | Working | `lab_view.big_room(parts: lab_core.Parts, count: u64) -> lab_core.Document` |  |
| `lab-app/block_move` | Rigid block moves for multi-selection and group gizmo drags | Working | `lab_mates.move_block(d: lab_core.Document, move lead: lab_core.Command, others: Vec<u64>) -> lab_core.Command` |  |
| `lab-app/bom` | Bill of materials export | Working | `lab_app.save_text(mut s: State, title: str, kind: str, text: str)` |  |
| `lab-app/bom_rows` | Bill of materials rows and CSV | Working | `lab_draw.bom_rows(d: lab_core.Document, parts: lab_core.Parts) -> Vec<BomRow>` |  |
| `lab-app/bottom_dock` | Bottom dock (final studio mockup) | Working | `lab_app.toggle_bottom_dock(mut s: State)` |  |
| `lab-app/bridge` | Viewport and I/O plumbing between worker threads and the UI thread (moved from M0 main.rs) | Working | `lab_app.on(mut s: State, move msg: Msg, mut c: ui.Cmds<Msg>)` |  |
| `lab-app/bundle` | Library bundles (saved assemblies) placed into the document | Working | `lab_catalog.bundle_command(d: lab_core.Document, parts: lab_core.Parts, b: Bundle, parent: lab_core.Parent, attach: lab_core.Attach, position: math.DVec3, rotation: math.DQuat) -> Option<(lab_core.Command, u64, u64)>` |  |
| `lab-app/catalog_book` | "Catalog…" | Working | `lab_app.catalog_sheet(s: State, mut v: ui.View<Msg>, t: lab_widgets.Look)` |  |
| `lab-app/catalog_update` | Background Thorlabs catalog update | Working | `lab_app.update_books(f: lab_catalog.Folders, known: Vec<(str, str, u64)>, ask: /str/ -> (Vec<u8>, str), tell: /str/ -> bool) -> str` |  |
| `lab-app/clipboard` | copy, cut, paste and duplicate of whole sets | Working | `lab_core.copy_nodes(d: Document, ids: Vec<u64>) -> Vec<Node>` |  |
| `lab-app/compare_panel` | In-app File > Compare with… panel | Working | `lab_app.compare_panel(s: State, mut v: ui.View<Msg>, t: lab_widgets.Look, w: f32, high: f32)` |  |
| `lab-app/constrain` | The constrain tool as the Constrain Components panel | Working | `lab_app.constrain_panel(s: State, mut v: ui.View<Msg>, t: lab_widgets.Look)` |  |
| `lab-app/context_menu` | The viewport's right-click menu | Working | `lab_app.layer_rows(s: State) -> Vec<str>` |  |
| `lab-app/controller` | Callback wiring, the edit pipeline, undo/redo, selection, toasts and refresh | Working | `lab_app.run_action(mut s: State, id: str)` |  |
| `lab-app/diagram` | The 2D Diagram workspace (Ctrl+2) | Working | `lab_draw.page(d: lab_core.Document, parts: lab_core.Parts, t: lab_optics.Trace, set: lab_core.PageSettings, o: PageOptions) -> Page` |  |
| `lab-app/diagram_image` | Draws the page of a very large 2D Diagram on a thread of its own, so the window stays usable meanwhile | Working | `lab_app.make_pages(fonts: Vec<str>, jobs: std.sync.Channel<PageJob>, done: std.sync.Channel<PageMade>)` |  |
| `lab-app/dialogs` | Native file dialogs (Win32 common dialogs, spec §7.6) | Working | `lab_app.choose_file(title: str) -> Option<str>` |  |
| `lab-app/diff` | Compare two versions of a project | Working | `lab_draw.compare(d: lab_core.Document, newer: lab_core.Document, parts: lab_core.Parts) -> Diff` |  |
| `lab-app/docks` | The panels around the page (docks.slint) | Working | `lab_app.reset_panels(mut s: State)` |  |
| `lab-app/dxf` | DXF outline import for custom platforms | Working | `lab_draw.outline_from_dxf(text: str) -> DxfOutline` |  |
| `lab-app/edit` | Pure edit pipeline | Working | `lab_mates.edit_field(d: lab_core.Document, parts: lab_core.Parts, id: u64, field: str, text: str, unit: lab_core.LengthUnit) -> Option<lab_core.Command>` |  |
| `lab-app/embed` | Parts and meshes embedded in a project file, so it opens on another machine | Working | `lab_catalog.collect(d: lab_core.Document, c: Catalog, libraries: [str], had: [(str, str)]) -> (Vec<Packed>, Vec<str>)` |  |
| `lab-app/export_png` | PNG export of the current view | Working | `lab_app.State.png_picture(mut s: State, wide: u64, high: u64, page: bool) -> Option<image.Image>` |  |
| `lab-app/file_drop` | Explorer file drop onto the window | Working | `lab_app.drop_files(mut s: State, paths: Vec<str>, x: f64, y: f64)` |  |
| `lab-app/files` | File flows, autosave timer and crash recovery | Working | `lab_app.open_path(mut s: State, path: str)` |  |
| `lab-app/import` | "Import STEP…" flow | Working | `lab_app.take_in(o: Order, tell: /str, f64/ -> bool) -> Arrived` |  |
| `lab-app/import_url` | "Import from URL…" | Working | `lab_app.download_step(url: str, folder: str, stop: // -> bool) -> str` |  |
| `lab-app/lib` | The LabSetup application logic library | Working | `lab_app.main() -> u8` |  |
| `lab-app/library` | The library sidebar | Working | `lab_app.library_panel(c: lab_catalog.Catalog, own: lab_catalog.Own, f: Filter, folded: Vec<str>) -> (Vec<LibraryRow>, str)` |  |
| `lab-app/live/features` | Named features (connectors and detected planes/axes) for the live commands; the bin supplies detection through FeatureLookup (it owns the mesh cache) | Working | `lab_agent.list_features(x: Desk, node: u64) -> str` |  |
| `lab-app/live/mcp` | labsetup-cli mcp | Working | `lab_agent.mcp_line(line: str, version: str) -> McpStep` |  |
| `lab-app/live/mod` | The live commands | Working | `lab_app.State.agent_line(mut s: State, ticket: u64, line: str, now: u64)` |  |
| `lab-app/live/pipe` | Local named-pipe transport for live control | Working | `lab_cli.call_window(pid: Option<u64>, line: str) -> str` |  |
| `lab-app/live/protocol` | Wire types for the live control channel | Working | `lab_agent.parse_request(line: str) -> Request` |  |
| `lab-app/live/read` | Answers the read commands as JSON, without touching the document | Working | `lab_agent.status_json(x: Desk) -> str` |  |
| `lab-app/live/resolve` | Turns one write request into one lab_core::Command, without touching the document | Working | `lab_agent.resolve(x: Desk, r: Request) -> Edit` |  |
| `lab-app/live/tools` | The one list of live commands | Working | `lab_agent.tools() -> Vec<Tool>` |  |
| `lab-app/main` | The program start | Working | `lab_app.main() -> u8` |  |
| `lab-app/measure` | The measure readout | Working | `lab_draw.measure_text(a: math.DVec3, b: math.DVec3, unit: lab_core.LengthUnit) -> str` |  |
| `lab-app/modes` | Quantum-circuit export | Working | `lab_draw.export_modes(d: lab_core.Document, parts: lab_core.Parts) -> str` |  |
| `lab-app/multi_select` | Pure multi-selection transitions | Working | `lab_core.Selection.click(s: Selection, d: Document, hit: Option<SelectionTarget>) -> Selection` |  |
| `lab-app/nudge` | Keyboard nudge and rotate of the selected set roots | Working | `lab_mates.nudge(d: lab_core.Document, ids: Vec<u64>, how: Nudge) -> lab_core.Command` |  |
| `lab-app/overlay` | Top-view labels and dimensions | Working | `lab_app.State.top_items(s: State, camera: lab_render.Camera, size: lab_render.PageSize) -> (Vec<TopLabel>, Vec<TopLine>)` |  |
| `lab-app/palette` | Command palette | Working | `lab_live.search(query: str) -> Vec<Feature>` | app actions only, no parts |
| `lab-app/part_box` | Floating part box | Working | `lab_app.open_part_box(mut s: State, id: u64)` |  |
| `lab-app/parts_panel` | Parts List drawer | Working | `lab_draw.bom_rows(d: lab_core.Document, parts: lab_core.Parts) -> Vec<BomRow>` |  |
| `lab-app/place` | Drops from the library | Working | `lab_mates.place_part(d: lab_core.Document, parts: lab_core.Parts, def: lab_core.PartDef, spot: Spot, free: bool) -> Option<Placement>` |  |
| `lab-app/preflight` | Setup Preflight | Working | `lab_draw.preflight(d: lab_core.Document, parts: lab_core.Parts, t: lab_optics.Trace, overlaps: [(u64, u64)]) -> Vec<Issue>` |  |
| `lab-app/preflight_panel` | Problems tab of the bottom dock | Working | `lab_draw.preflight(d: lab_core.Document, parts: lab_core.Parts, t: lab_optics.Trace, overlaps: [(u64, u64)]) -> Vec<Issue>` |  |
| `lab-app/profile` | The coupling into a fiber coupler and the beam height above the table | Working | `lab_draw.coupling_readout(d: lab_core.Document, parts: lab_core.Parts, t: lab_optics.Trace, coupler: u64) -> Vec<str>` |  |
| `lab-app/profile_panel` | Beam profile tab of the bottom dock | Working | `lab_app.profile_pane(s: State, mut v: ui.View<Msg>, t: lab_widgets.Look, w: f32, high: f32)` |  |
| `lab-app/relations` | The relationships tree in the node inspector | Working | `lab_mates.relations(d: lab_core.Document, id: u64) -> Vec<Relation>` |  |
| `lab-app/scene` | Scene-tree handlers | Working | `lab_app.scene_lines(s: State) -> Vec<Line>` |  |
| `lab-app/scene_dock` | The Scene tab of the left dock | Working | `lab_app.scene_rows(d: lab_core.Document, parts: lab_core.Parts, issues: Vec<lab_draw.Issue>, mounts: bool) -> Vec<SceneRow>` |  |
| `lab-app/session` | Application session | Working | `lab_app.State.is_changed(s: State) -> bool` |  |
| `lab-app/settings_ui` | Settings window | Working | `lab_app.State.settings_step(mut s: State, id: str)` |  |
| `lab-app/stock` | Per-user lab stock and unit prices (%APPDATA%\LabSetup\stock.json), keyed by vendor:part | Working | `lab_draw.order_costs(rows: [BomRow], book: StockBook) -> CostSummary` |  |
| `lab-app/svg` | Vector top-view export | Working | `lab_draw.top_view_svg(d: lab_core.Document, parts: lab_core.Parts, t: lab_optics.Trace, set: lab_core.PageSettings) -> str` |  |
| `lab-app/svg_beams` | Beams drawn at their width in the 2D diagram | Working | `lab_draw.beam_radius(q_re: f64, q_im: f64, lm2: f64, z: f64) -> f64` |  |
| `lab-app/svg_panel` | The 2D export panel and the 2D Diagram editor share this draft editor | Working | `lab_draw.Editor.action(mut e: Editor, g: Diagram, all: Vec<Symbol>, action: str) -> bool` |  |
| `lab-app/svg_symbols` | Schematic symbols for the SVG export, from the SVG components folder | Working | `lab_draw.symbol_for(all: Vec<Symbol>, part: str, kind: str, generator: str, lens: str) -> Option<u64>` |  |
| `lab-app/thumbs` | Library thumbnails | Working | `lab_app.picture_of_part(parts: Vec<Piece>, file: str, fresh: bool) -> Vec<u8>` |  |
| `lab-app/transform` | Gizmo drags | Working | `lab_mates.Drag.update(g: Drag, d: lab_core.Document, parts: lab_core.Parts, ray: Ray, shift: bool, ctrl: bool) -> Option<lab_core.Command>` |  |
| `lab-app/ui_models` | Persistent Slint list models and the fill_* functions copying view data into Slint (D16) | Working | `lab_app.draw(s: State, mut v: ui.View<Msg>)` |  |
| `lab-app/update` | In-app updates and What's new | Working | `lab_app.newer_release(json: str, current: str) -> Option<Release>` |  |
| `lab-app/view_cube` | M8 view cube | Working | `lab_widgets.cube_faces(turn: f64, tilt: f64, size: f64) -> Vec<CubeFace>` |  |
| `lab-app/views` | Pure document -> view models and preview generators | Working | `lab_app.scene_rows(d: lab_core.Document, parts: lab_core.Parts, issues: Vec<lab_draw.Issue>, mounts: bool) -> Vec<SceneRow>` |  |
| `lab-app/window_chrome` | The window has no OS title bar (no-frame) | Working | `lab_app.menu_bar(s: State, mut v: ui.View<Msg>, t: lab_widgets.Look)` |  |
| `lab-app/wizard` | The connector wizard | Working | `lab_import.connector_wizard(def: lab_core.PartDef, move mesh: lab_geom.Mesh) -> Wizard` |  |
| `lab-app/zone` | Zone edit from the Room ribbon (Rect zone / Round zone) | Working | `lab_view.reshape_zone(grip: Grip, start: Option<lab_core.ZoneShape>, round: bool, p: math.DVec2, l: Option<Lattice>) -> Option<lab_core.ZoneShape>` |  |

## Module: lab-catalog

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `lab-catalog/book` | Vendor catalog books | Working | `lab_catalog.read_book(json: [u8]) -> Vec<BookItem>` |  |
| `lab-catalog/db` | SQLite catalog database | Working | `lab_catalog.Books.search(b: Books, query: str, category: str, limit: u64) -> (Vec<u64>, u64)` |  |
| `lab-catalog/lib` | Part definition library | Working | `lab_catalog.load(dirs: [LibraryDir]) -> Loaded` |  |
| `lab-catalog/thorlabs` | Thorlabs store-search requests, response parsing and the query plan for a full update | Working | `lab_catalog.read_shop_page(json: [u8], section: str) -> ShopPage` |  |

## Module: lab-core

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `lab-core/command` | Edits to a Document, each returning its inverse so it can be undone | Working | `lab_core.apply_with_groups(mut d: Document, move command: Command) -> Applied` |  |
| `lab-core/history` | Undo/redo with state ids | Working | `lab_core.History.execute(mut h: History, mut d: Document, move command: Command) -> ChangeSet` |  |
| `lab-core/holes` | Tapped-hole grids | Working | `lab_core.compute_holes(p: Platform) -> HoleSet` |  |
| `lab-core/limits` | Hard limits on document values | Working | `lab_core.Document.problems(d: Document) -> Vec<str>` |  |
| `lab-core/migrate` | Loading projects | Working | `lab_core.migrate(d: std.json.Value, from: u64, mut notes: Vec<str>) -> std.json.Value` |  |
| `lab-core/model` | Document types | Working | `lab_core.Document.from_json(text: str) -> Loaded` |  |
| `lab-core/outline` | Platform outlines | Working | `lab_core.Outline.flatten(o: Outline) -> Vec<math.DVec2>` |  |
| `lab-core/part` | Catalog part definitions | Working | `lab_core.Parts.get(p: Parts, id: str) -> Option<view PartDef>` |  |
| `lab-core/prefs` | Per-user display preferences | Working | `lab_app.State.read_settings(mut s: State)` |  |
| `lab-core/presets` | Platform presets, automatic naming and the File > New document | Working | `lab_core.platform_from_preset(d: Document, preset: Preset, id: u64, on: Option<u64>) -> Platform` |  |
| `lab-core/room` | The room | Working | `lab_core.reshape_room(d: Document, outline: Vec<math.DVec2>) -> Change` |  |
| `lab-core/sample` | A small demo setup | Working | `lab_core.demo_document() -> Document` |  |
| `lab-core/selection` | What the user has selected | Working | `lab_core.Selection.click(s: Selection, d: Document, hit: Option<SelectionTarget>) -> Selection` |  |
| `lab-core/units` | Length units, parsing and formatting | Working | `lab_core.parse_length(text: str, default_unit: LengthUnit) -> f64` |  |
| `lab-core/validate` | Validation rules and their user-facing errors, plus the non-fatal repairs run on load | Working | `lab_core.Document.problems(d: Document) -> Vec<str>` |  |

## Module: lab-file

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `lab-file/atomic` | Crash-safe file replacement | Working | `lab_file.write_whole(path: str, bytes: Vec<u8>)` |  |
| `lab-file/autosave` | Autosave and crash recovery | Working | `lab_file.find_recoverable(root: str, own: str) -> Vec<Claimed>` |  |
| `lab-file/project` | Loading and saving projects | Working | `lab_file.open(path: str) -> Project` |  |
| `lab-file/settings` | Per-user settings (display unit, wall display, last folder) | Working | `lab_file.load_settings(path: str) -> Settings` |  |
| `lab-file/worker` | The I/O worker | Working | `lab_app.keep_files(root: str, pid: u64, jobs: std.sync.Channel<FileJob>, done: std.sync.Channel<News>)` |  |
| `lab-file/zip` | The zip subset LabSetup needs | Working | `lab_file.decode(bytes: [u8], path: str) -> Project` | the zip package of Blood does the packing |

## Module: lab-geom

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `lab-geom/distance` | Point-in-polygon and distance queries | Working | `lab_geom.distance_to_region(points: [math.DVec2], p: math.DVec2) -> f64` |  |
| `lab-geom/fillet` | Corner fillets flattened into a closed polyline | Working | `lab_geom.flatten_fillets(corners: [FilletCorner], tolerance: f64, max_points: u64, limits: PolygonLimits) -> Vec<math.DVec2>` |  |
| `lab-geom/mesh` | Triangle meshes | Working | `lab_geom.extrude(outline: [math.DVec2], z0: f64, z1: f64) -> TriMesh` |  |
| `lab-geom/polygon` | Simple-polygon validation and basic polygon measures | Working | `lab_geom.validate_simple_polygon(points: [math.DVec2], limits: PolygonLimits)` |  |
| `lab-geom/triangulate` | Ear-clipping triangulation of simple polygons | Working | `lab_geom.triangulate(points: [math.DVec2]) -> Vec<u32>` |  |
| `lab-geom/walls` | Mitred room walls with real openings | Working | `lab_geom.wall_meshes(outline: [math.DVec2], height: f64, thickness: f64, holes: [WallHole]) -> Vec<WallBody>` |  |

## Module: lab-import

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `lab-import/features` | Planes and axes inferred from triangles | Working | `lab_import.detect_features(mesh: lab_geom.Mesh) -> Vec<lab_core.Feature>` |  |
| `lab-import/fit` | Fits a round hole's axis from mesh triangles around a clicked point | Working | `lab_import.fit_axis(mesh: lab_geom.Mesh, point: math.DVec3, normal: math.DVec3) -> Option<Hole>` |  |
| `lab-import/glb` | The small GLB subset step2glb writes and LabSetup stores | Working | `lab_step.read_glb(bytes: [u8], level: u64) -> Vec<Skin>` |  |
| `lab-import/lib` | Vendor STEP import | Working | `lab_app.take_in(o: Order, tell: /str, f64/ -> bool) -> Arrived` |  |
| `lab-import/lod` | Quadric-error edge-collapse decimator for LOD0..2 (Garland–Heckbert; meshopt is not in the offline registry) | Working | `lab_geom.reduce_mesh(mesh: Mesh, triangles: u64) -> Mesh` |  |
| `lab-import/snaps` | Joint-origin snaps on a part mesh | Working | `lab_import.snap_points(r: Relief, point: math.DVec3, normal: math.DVec3, radius: f64) -> Option<Snap>` |  |

## Module: lab-mates

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `lab-mates/constraints` | Feature constraints (Mate, Flush, Concentric, Angle) and their solver | Working | `lab_mates.solve(from: (math.DVec3, math.DQuat), cons: [lab_core.Constraint]) -> (math.DVec3, math.DQuat)` |  |
| `lab-mates/joints` | Closed-form joints | Working | `lab_mates.joint_pose(joint: lab_core.Joint) -> (math.DVec3, math.DQuat)` |  |
| `lab-mates/lib` | Connector compatibility, mate poses and hole snap | Working | `lab_mates.mate_pose(parent: lab_core.Frame, child: lab_core.Frame, slide: f64, twist: f64) -> (math.DVec3, math.DQuat)` |  |
| `lab-mates/solver` | Beam-height stack solver | Working | `lab_mates.solve_stack(mount: lab_core.PartDef, beam_height: f64, parts: lab_core.Parts) -> StackSolution` |  |

## Module: lab-optics

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `lab-optics/coupling` | Beam chains, the Gaussian overlap with a fiber mode and the lens that would match best | Working | `lab_optics.Trace.best_lens(t: Trace, i: u64, ports: [Port], wavelength_nm: f64, mfd_mm: f64) -> Option<LensMatch>` |  |
| `lab-optics/lib` | Beam trace and Gaussian beam size | Working | `lab_view.trace_blocked(d: lab_core.Document, parts: lab_core.Parts, near: Nearby) -> lab_optics.Trace` |  |
| `lab-optics/pol` | Polarization of the beam axis | Working | `lab_optics.polarization_of(f: Field, dir: math.DVec3, h: math.DVec3) -> Polarization` |  |

## Module: lab-parts

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `lab-parts/lib` | Parametric part generators | Working | `lab_parts.build(def: lab_core.PartDef, params: lab_core.Params) -> Look` |  |

## Module: lab-ui

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `lab-ui/lib` | The LabSetup user interface, written in Slint (ui/*.slint) | Working | `lab_app.draw(s: State, mut v: ui.View<Msg>)` |  |

## Module: lab-viewport

| Id | LabSetup function | State | Blood function | Limits |
|---|---|---|---|---|
| `lab-viewport/beam_camera` | The Beam Camera probe | Working | `lab_view.beam_camera_probe(t: lab_optics.Trace, camera: lab_render.Camera, size: lab_render.PageSize, at: math.DVec2, reach: f64) -> Option<math.DVec3>` |  |
| `lab-viewport/beams` | Laser beams | Working | `lab_view.build_scene(d: lab_core.Document, parts: lab_core.Parts, t: lab_optics.Trace) -> Scene3` |  |
| `lab-viewport/big_room` | Made-up rooms with thousands of parts, for speed and correctness tests (not used by the app) | Working | `lab_view.big_room(parts: lab_core.Parts, count: u64) -> lab_core.Document` |  |
| `lab-viewport/camera` | CAD-style orbit camera | Working | `lab_render.Camera.orbit(mut c: Camera, turn: f64, tilt: f64, around: math.DVec3)` |  |
| `lab-viewport/collide` | Collision detection between placed part nodes (broad-phase OBB + narrow-phase mesh SAT) | Working | `lab_view.Nearby.update(mut b: Nearby, d: lab_core.Document, parts: lab_core.Parts, shelf: Shelf)` |  |
| `lab-viewport/export` | PNG export of the current view | Working | `lab_app.State.png_picture(mut s: State, wide: u64, high: u64, page: bool) -> Option<image.Image>` |  |
| `lab-viewport/feature_pick` | Feature-pick mode of the constrain tool | Working | `lab_view.pick_feature(s: Scene3, d: lab_core.Document, c: lab_render.Camera, size: lab_render.PageSize, at: math.DVec2) -> Option<Touch>` |  |
| `lab-viewport/gizmo` | Move/rotate gizmo for the selected node | Working | `lab_view.gizmo(d: lab_core.Document, parts: lab_core.Parts, id: u64, tool: lab_mates.Tool) -> Option<Gizmo>` |  |
| `lab-viewport/glb` | Imported parts (Geometry::Mesh) | Working | `lab_step.read_glb(bytes: [u8], level: u64) -> Vec<Skin>` |  |
| `lab-viewport/hole_material` | Hole rendering for platform tops (M1 spec §5.5) | Working | `lab_render.Painter.draw(mut p: Painter, s: Scene, c: Camera, shot: Shot, rev: u64, selected: [u64], marked: [u64])` |  |
| `lab-viewport/host` | Runs the Bevy app on its own thread and drives it on demand | Working | `lab_render.Painter.draw(mut p: Painter, s: Scene, c: Camera, shot: Shot, rev: u64, selected: [u64], marked: [u64])` | drawn by the processor, or by an NVIDIA card (lab_cuda) |
| `lab-viewport/inspect` | Inspect mode for the connector wizard | Working | `lab_view.inspect_part(def: lab_core.PartDef, params: lab_core.Params, model: Option<view lab_render.Model>, marks: [lab_core.Frame]) -> Scene3` |  |
| `lab-viewport/isolate` | Isolate one platform | Working | `lab_view.isolate_platform(d: lab_core.Document, id: u64) -> Vec<u64>` |  |
| `lab-viewport/lib` | The LabSetup 3D viewport | Working | `lab_view.build_scene(d: lab_core.Document, parts: lab_core.Parts, t: lab_optics.Trace) -> Scene3` |  |
| `lab-viewport/measure` | The measure tool | Working | `lab_view.measure_point(s: Scene3, d: lab_core.Document, c: lab_render.Camera, size: lab_render.PageSize, at: math.DVec2) -> Option<math.DVec3>` |  |
| `lab-viewport/mesh` | Conversion of lab_geom triangle meshes (document space | Working | `lab_render.Scene.add_mesh(mut s: Scene, m: lab_geom.TriMesh, position: math.DVec3, rotation: math.DQuat, like: Face, counts: bool)` |  |
| `lab-viewport/nearby` | Which part pieces are near a box or a ray, kept up to date from one collision check to the next | Working | `lab_view.Nearby.first_hit(b: Nearby, d: lab_core.Document, parts: lab_core.Parts, from: math.DVec3, way: math.DVec3, reach: f64, own: [Option<u64>; 2]) -> Option<(u64, f64)>` |  |
| `lab-viewport/outline` | Selection outline by inverted hull | Working | `lab_render.Painter.draw(mut p: Painter, s: Scene, c: Camera, shot: Shot, rev: u64, selected: [u64], marked: [u64])` |  |
| `lab-viewport/overlay` | Top-view labels and dimension lines | Working | `lab_app.State.top_items(s: State, camera: lab_render.Camera, size: lab_render.PageSize) -> (Vec<TopLabel>, Vec<TopLine>)` |  |
| `lab-viewport/part_box` | Floating part box | Working | `lab_app.open_part_box(mut s: State, id: u64)` |  |
| `lab-viewport/picking` | Hover and click selection by ray casting against scene meshes, and selection highlights | Working | `lab_render.pick(s: Scene, c: Camera, size: PageSize, at: math.DVec2) -> (Under, f64)` |  |
| `lab-viewport/place` | Library drag-and-drop into the scene | Working | `lab_view.place_ghost(s: Scene3, d: lab_core.Document, parts: lab_core.Parts, part: str, c: lab_render.Camera, size: lab_render.PageSize, at: math.DVec2, free: bool) -> Option<lab_mates.Placement>` |  |
| `lab-viewport/platform` | Platforms in the scene | Working | `lab_view.platform_mesh(p: lab_core.Platform) -> lab_geom.TriMesh` |  |
| `lab-viewport/room` | The room | Working | `lab_render.wall_hides(w: Wall, eye: math.DVec3, targets: [math.DVec3]) -> bool` |  |
| `lab-viewport/scene` | Builds Bevy entities from document snapshots | Working | `lab_view.build_scene(d: lab_core.Document, parts: lab_core.Parts, t: lab_optics.Trace) -> Scene3` |  |
| `lab-viewport/sync` | Incremental scene sync, planned purely from documents and change sets | Working | `lab_view.Scene3.follow(mut s: Scene3, d: lab_core.Document, parts: lab_core.Parts, t: lab_optics.Trace, old: [u64], veil: Veil, shelf: Shelf) -> bool` |  |
| `lab-viewport/thumbnail` | Offscreen library thumbnails | Working | `lab_render.thumbnail(s: Scene, size: u64) -> Vec<u8>` |  |
| `lab-viewport/zone` | The zone tool (Room ribbon > Rect zone / Round zone) | Working | `lab_view.reshape_zone(grip: Grip, start: Option<lab_core.ZoneShape>, round: bool, p: math.DVec2, l: Option<Lattice>) -> Option<lab_core.ZoneShape>` |  |
