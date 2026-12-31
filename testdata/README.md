# Reference files

All files here were written by the Rust LabSetup. The first ones came from an installed copy that was thought to be
0.0.27 but was 0.0.25; `info`, `list`, `bom` and `validate` of 0.0.27 were compared with them later and are identical.
The `outline`, `symbols` and `physics` files were made with 0.0.27. The Blood tests compare against them, byte for byte
where the file is text and within 1e-6 where it holds beam numbers.

| File | Made from |
|---|---|
| `demo.*` | LabSetup's built-in demo project |
| `new.*` | an empty new project |
| `mixed.*` | a small made-up beam line with every kind of optic on a turned table |
| `crowded.*` | the demo with fifty parts put on the table at random, so that many overlap and stand in beams. The `problems` and `segments` files hold what the window of 0.0.27 answered (`labsetup-cli live problems` and `live beams`); its segments give source, start and end only |
| `beams.*` | two lasers, wave plates, a polarizing and a plain splitter, a fiber coupler linked to a fiber output and a second coupler, made by `scripts/make_beam_projects.py`; `beams.changed` is the same project after some edits |
| `page27.labsetup` | the demo with a page drawn by hand in the window of 0.0.27: every kind of 2D item, a group, turned and moved parts, a moved name and two pages; without its thumbnail |
| `*.labsetup`, `*.json` | the project file, and the same project as JSON |
| `*.segments.tsv` | every beam piece: source, start, end, beam radius at both ends, power, path, polarization, wavelength, depth, part and surface hit |
| `cli/*.txt` | the output of `labsetup-cli` for `info`, `list`, `bom`, `validate` and `catalog`; `physics` is `validate --physics` |
| `cli/*.info.json`, `*.list.json`, `*.modes.json`, `*.diff.*` | `info --json`, `list --json`, `export-modes` and `diff` of 0.0.27 |
| `cli/beam_numbers.json` | what the window of 0.0.27 answered to `live beam-paths`, `beam-profile` and `beam-at` for four projects |
| `demo_v1.json` | the demo as a project of format 1, for the migration; `live/v1.list.json` is `labsetup-cli list --json` of it |
| `room-57.json` | LabSetup's made-up big room with 57 parts (`big_room.rs`) |
| `live/answers.tsv`, `live/after.json` | what the window of 0.0.27 answered to live commands on the demo, and the project after them |
| `live/help.txt`, `live/mcp-in.txt`, `live/mcp-out.txt` | `labsetup-cli live help`, and lines sent to `labsetup-cli mcp` with its answers |
| `cli/*.svg` | the 2D page from `labsetup-cli export-svg`, with real outlines and with symbols |

No user project and no vendor CAD is in this folder. `cli/catalog*.txt` was made with an empty user library,
so it holds the built-in parts only. To make the `cli` files again, run `labsetup-cli <command> testdata/<name>.labsetup`.
Git must not change line ends here; `.gitattributes` sees to that.
