# lab_step: STEP files to triangles

Takes the bytes of a STEP file and gives meshes with their colours, the size, the faces that could not be read, and the
bytes of a GLB file. All in Blood: no window, no files, no other program. Needs only `lab_geom` and `math`.

## Example

A program that turns a STEP file into a GLB file: `step_to_glb part.step part.glb`. It is in `examples/step_to_glb`.

`package.blood`:

```blood
Package {
    name: "step_to_glb"
    version: "0.1.0"
    entry: "step_to_glb.main"
    caps: [.Fs, .Env, .Stdio]
    deps: [
        Dep { name: "lab_step", source: .Path { path: "../../lab_step" } }
    ]
}
```

`main.blood`:

```blood
/// step_to_glb part.step part.glb
namespace step_to_glb

pub fn main() -> u8 {
    provide { std.sys.Host } {
        let args = std.os.args()
        if args.len() != 2 { std.sys.Stdio.eprintln("usage: step_to_glb part.step part.glb"); return 2 }
        let .Some(bytes) = (try std.sys.Fs.read(args[0])).ok() else { std.sys.Stdio.eprintln("${args[0]} cannot be read."); return 2 }
        let made = try { lab_step.convert(bytes, lab_step.Wish {})? } catch { lab_step.StepError { text, .. } => { std.sys.Stdio.eprintln(text); return 1 } }
        for s in made.skipped { std.sys.Stdio.eprintln(s) }
        std.sys.Stdio.eprintln("${made.name}: ${made.triangles()} triangles, ${made.coats.len()} colours")
        if (try std.sys.Fs.write_atomic(args[1], made.glb())).ok().is_none() { std.sys.Stdio.eprintln("${args[1]} cannot be written."); return 2 }
        0
    }
}
```

## What it offers

| Name | What it does |
|---|---|
| `convert(bytes, wish) -> Made` | everything in one call; fails with `StepError`, whose `text` is a sentence for the user |
| `Wish` | `y_up` (true: the file has y up, as SolidWorks writes it; the mesh gets z up), `fine` (`gap`: mm between mesh and shape, 0.05; `turn`: angle between two pieces in radians, 0.1), `coat` (the look of faces without a colour) |
| `Made` | what comes out. `parts`: each the number of its coat and an indexed `lab_geom.Mesh` in millimetres; `coats`; `name`; `coloured` (false: the file has no colours); `faces`; `solids`: solids and shells as the file defines them, so an assembly that shows one solid many times has 1; `skipped`: one sentence for each thing that is missing; `turn`: the angle used |
| `Made.triangles()`, `.bounds()`, `.glb()` | how many triangles, the lowest and highest corner, the GLB file |
| `start`, then `next` until false, then `finish` | the same in small steps, for a progress bar and Cancel |
| `read_glb`, `read_levels`, `write_glb` | GLB files as `write_glb` makes them, also with several levels of detail |

### Parameters and results

```blood
convert(bytes: [u8], move wish: Wish) -> Made  fails StepError
start(bytes: [u8], move wish: Wish) -> Conversion  fails StepError
Conversion.next() -> bool        // one face more; false when all are done. fails StepError
Conversion.progress() -> f64     // 0 to 1
Conversion.done() -> u64         // faces done
Conversion.finish() -> Made      // fails when next has not given false yet
Made.triangles() -> u64
Made.bounds() -> (math.DVec3, math.DVec3)
Made.glb() -> Vec<u8>
read_glb(bytes: [u8], level: u64) -> Vec<Skin>  fails StepError   // level 0 is the finest; too high a number gives the coarsest
read_levels(bytes: [u8]) -> Vec<Vec<Skin>>  fails StepError       // up to three, finest first; for a file with one, two coarser ones are made
write_glb(coats: [Coat], levels: [Vec<(u64, lab_geom.Mesh)>]) -> Vec<u8>   // each mesh with the number of its coat

Fine { gap: f64 = 0.05, turn: f64 = 0.1 }                          // millimetres, radians
Coat { color: [f32; 4], metal: f32 = 0.1, rough: f32 = 0.5 }       // linear red, green, blue, and how solid
Skin { coat: Option<Coat>, mesh: lab_geom.Mesh }
StepError { text: str }                                            // plus `whole`, for use inside
```

- `gap` must be 0.001 or more (`LEAST_GAP`) and `turn` 0.01 or more (`LEAST_TURN`). Smaller, zero, negative and
  not-a-number values fail at once in `start`.
- `progress()` can go back to 0: a file with too many triangles is cut again with a larger angle, up to three times.

```blood
let c = lab_step.start(bytes, lab_step.Wish { fine: lab_step.Fine { gap: 0.02, turn: 0.05 } })?
while c.next()? { show(c.progress()) }     // leave the loop to cancel
let made = c.finish()?
```

Names without `pub` are for this package only, although Blood 0.0.27 lets others reach some of them. They can change.

## Limits

- **Read:** solids and shells of planes, cylinders, cones, spheres, tori, swept, turned, offset, trimmed, Bezier and B-spline
  surfaces (also rational), assemblies, colours, inch and other units, and hidden parts (left out).
- **Not read, but named in `skipped`:** shapes made of ready triangles (`TESSELLATED_...`, `TRIANGULATED_...`), shapes made by
  adding and cutting (CSG), composite and offset curves, composite surfaces, solids that the file does not place, and faces
  whose outline crosses itself.
- **Left out without a word:** lines and points without surfaces, dimensions and notes, materials, layers that are only named.
- Parts that are kept in separate files are not fetched. A ZIP archive (`.stpZ`) is not opened, but named as such.
- A file of which no face can be used is an error, also when it is empty, cut off or damaged.
- Above 150 000 triangles the file is cut again with a larger angle, up to 0.5; `Made.turn` tells which one. For more
  triangles than that there is no switch.
- `y_up` is a guess that the caller makes; STEP does not say which axis is up.
- The GLB file keeps millimetres and z up, as LabSetup stores it, not metres and y up as glTF asks for. Other viewers show the
  part lying on its back and 1000 times too large. `read_glb` is made for these files; it does not read textures,
  compressed meshes or animation.

## Use it in another project

Blood takes a package by path only from inside the same workspace. So there are two ways:

- **In your workspace:** copy `lab_step` and `lab_geom` next to the folder of your program and name every folder in `workspace.blood`:

  ```blood
  Workspace {
      toolchain: "0.0.27"
      members: ["lab_step", "lab_geom", "app"]
  }
  ```

  A program in the folder `app` then takes a library with `Dep { name: "NAME", source: .Path { path: "../NAME" } }`; the path counts
  from the folder of the package. Build it with `blood build <package>.main --release -o app.exe`.
- **From git:** name the repository, a commit and the folder. Nothing is copied:

  ```blood
  Dep { name: "NAME", source: .Git { url: "https://...", rev: "<commit>", path: "NAME" } }
  ```

  With a repository on your own disk in place of `https`, set the variable `BLOOD_PKG_ALLOW_LOCAL=1`.

After a change of dependencies run `blood pkg lock`.

## Licence

GNU Affero General Public License, version 3, like OptoTable: see `LICENSE` in the top folder of the repository.
