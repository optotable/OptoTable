# lab_render: 3D pictures

Draws a scene of triangles into pixels: light, shadows, metal, see-through things, smooth edges, a camera, and what is
under the pointer. It knows no window and no files, and needs only `lab_geom` and `math`. It draws on
all processor cores, so its `Dep` says `caps: [.Scheduler]`.

## Example

A program that saves a picture of two shapes: `one_picture out.png`. It is in `examples/one_picture`.

`package.blood`:

```blood
Package {
    name: "one_picture"
    version: "0.1.0"
    entry: "one_picture.main"
    caps: [.Fs, .Env, .Stdio, .Scheduler]
    deps: [
        Dep { name: "lab_geom", source: .Path { path: "../../lab_geom" } }
        Dep { name: "lab_render", source: .Path { path: "../../lab_render" }, caps: [.Scheduler] }
        Dep { name: "image", source: .Blood }
        Dep { name: "math", source: .Blood }
    ]
}
```

`main.blood`:

```blood
/// Draws a box and a cylinder and saves the picture:  one_picture out.png
namespace one_picture

/// Two shapes with their looks. Lengths are in millimetres, and +Z is up.
priv fn shapes() -> lab_render.Scene {
    let s = lab_render.Scene {}
    s.stuffs = [
        lab_render.Stuff { color: lab_render.rgb(40.0, 110.0, 200.0) }
        lab_render.Stuff { color: lab_render.rgb(200.0, 200.0, 205.0), metal: 0.9, rough: 0.3 }
    ]
    // Without a number in `node` a shape is drawn, but `pick` does not find it.
    s.add_mesh(lab_geom.box_mesh(math.DVec3.new(60.0, 40.0, 10.0)), math.DVec3.ZERO, math.DQuat.IDENTITY, lab_render.Face { node: 1, ..lab_render.like(0) }, true)
    s.add_mesh(lab_geom.cylinder_mesh(12.0, 40.0, 64), math.DVec3.new(0.0, 0.0, 25.0), math.DQuat.IDENTITY, lab_render.Face { node: 2, ..lab_render.like(1) }, true)
    move s
}

pub fn main() -> u8 {
    provide { std.sys.Host, std.tasks.PoolTasks } {
        let args = std.os.args()
        if args.len() != 1 { std.sys.Stdio.eprintln("usage: one_picture out.png"); return 2 }
        let s = shapes()
        let p = lab_render.Painter {}
        let grey = math.Vec3.new(60.0, 62.0, 68.0)
        p.draw(s, s.portrait(), lab_render.Shot { wide: 640, high: 400, sky: [grey, grey, grey] }, 1, [], [])
        let .Some(png) = (try image.png_encode(image.Image { w: 640, h: 400, pixels: p.pixels.clone() })).ok() else { return 1 }
        if (try std.sys.Fs.write_atomic(args[0], png)).ok().is_none() { std.sys.Stdio.eprintln("${args[0]} cannot be written."); return 2 }
        0
    }
}
```

A window with a part that can be turned, and a view cube from `lab_widgets`, is in `examples/step_viewer`.

## What it offers

| Name | What it does |
|---|---|
| `Scene` | `stuffs` (looks) and `faces` (triangles). `add_mesh` puts in a plain mesh; `add_model` a `Model`, a part with up to three levels of detail, of which the right one is drawn. `lo` and `hi` are the box around it |
| `Stuff`, `stuff_of`, `rgb`, `light_of` | a look: linear colour, metal, rough, see-through (`alpha`), `lit: false` for things that glow |
| `Camera` | `orbit`, `pan`, `zoom`, `frame` (fit a box), `place` (point to page) and `ray` (page to line); `flat: true` is a view without perspective. `Scene.portrait` gives one that shows everything |
| `Painter.draw` | draws into `Painter.pixels`: 4 bytes for each pixel, red, green, blue, alpha, rows from the top. Keep the painter; it keeps its memory. `rev` is any number that you change when the scene changes, so that the shadows are made again. `selected` parts are coloured blue, `marked` ones get an orange outline; both are lists of `Face.node` numbers |
| `Shot` | the size, the colours behind the scene, `quick` for a coarser picture while things move |
| `pick`, `pick_face`, `pick_point` | the part, triangle or point under the pointer |
| `Scene.changed(from, to)` | names faces that you changed yourself, for a painter that keeps the scene, such as `lab_cuda.Card`; `Painter` does not need it |
| `plan`, `Tables`, `rules` and the rest of `plan.blood` | what both painters share |
| `PageSize` | the size of the page for `Camera` and `pick`; use the unit of your pointer places |
| `next_fine` | how fine the next picture should be, from the time the last one took, to stay smooth |
| `thumbnail` | a small square picture with a clear ground |

### Parameters and results

```blood
Scene.add_mesh(m: lab_geom.TriMesh, position: math.DVec3, rotation: math.DQuat, like: Face, counts: bool)   // counts: part of lo and hi
Scene.add_model(m: Model, position: math.DVec3, rotation: math.DQuat, node: u64)     // brings its own looks
Scene.bounds_of(nodes: [u64]) -> (math.DVec3, math.DVec3)     // of all when empty
Scene.portrait() -> Camera
like(stuff: u32) -> Face                                      // a Face to fill: Face { node: 2, ..like(1) }
Model { levels: Vec<Vec<(Stuff, lab_geom.Mesh)>> }            // finest first, one to three levels
stuff_of(color: [f32; 4], metal: f32, rough: f32) -> Stuff    // linear colour, as in GLB and `lab_step.Coat`
rgb(r: f64, g: f64, b: f64) -> math.Vec3                      // 0 to 255 to linear; light_of(v) for one value from 0 to 1

Camera { target: math.DVec3, distance: f64, turn: f64, tilt: f64, flat: bool = false }
Camera.orbit(turn: f64, tilt: f64, around: math.DVec3)        // radians more, around a point that stays where it is seen
Camera.pan(right: f64, up: f64)                               // parts of the page height
Camera.zoom(factor: f64, right: f64, up: f64)                 // above 1 goes nearer; the point there stays (0, 0 is the middle)
Camera.frame(lo: math.DVec3, hi: math.DVec3, size: PageSize)
Camera.axes() -> (right, up, forward)
Camera.place(p: math.DVec3, size: PageSize) -> Option<math.DVec2>     // none behind the eye
Camera.ray(at: math.DVec2, size: PageSize) -> (from, direction)

PageSize { width: f64, height: f64 }
Shot { wide: u64, high: u64, sky: [math.Vec3; 3], quick: bool = false, shadows: bool = true, clear: bool = false, .. }
Painter.draw(s: Scene, c: Camera, shot: Shot, rev: u64, selected: [u64], marked: [u64])  needs std.tasks.Tasks
Painter.pixels: Vec<u8>, Painter.drawn: u64                   // the picture, and how many triangles it took

pick(s: Scene, c: Camera, size: PageSize, at: math.DVec2) -> (Under, f64)
pick_face(..same..) -> (Option<u64>, f64)                     // the number of the face in Scene.faces
pick_point(..same..) -> Option<(math.DVec3, math.DVec3)>      // the place and the direction of the face there
next_fine(now: f32, took_ns: u64) -> f32                      // 0.5 to 1; draw with that many pixels per point
thumbnail(s: Scene, size: u64) -> Vec<u8>  needs std.tasks.Tasks
```

- `pick` gives what is hit and how far it is in millimetres: `.Part(node)`, `.Table(number)`, or `.Nothing` with 1e9. Faces with
  `node: 0` and `table: 0` are never hit, so give your parts numbers from 1.
- `sky` holds stored colours from 0 to 255: in the middle, half way out, in the corners.
- A face whose `stuff` is not in `stuffs` is not drawn.

A part of `lab_step` becomes a scene like this (its mesh shares corners, so it goes into `add_model`, not `add_mesh`):

```blood
let looks: Vec<lab_render.Stuff> = [lab_render.stuff_of(c.color, c.metal, c.rough) for c in made.coats]
let model = lab_render.Model { levels: [[(looks[p.0], p.1.clone()) for p in made.parts]] }
let scene = lab_render.Scene {}
scene.add_model(model, math.DVec3.ZERO, math.DQuat.IDENTITY, 1)
let camera = scene.portrait()
```

For a large part make coarser levels with `lab_geom.levels_of(made.parts)` and put in one list for each.

`Wall`, `Grid`, `ZoneMark`, `Face.table` and `Shot.zoned` are for rooms, walls that make way for the camera, and tables with many
holes. Leave them empty when you have none.

## Limits

- **The processor draws**, on all cores (`std.tasks.PoolTasks`). [lab_cuda](../lab_cuda/README.md) draws the same pictures on an NVIDIA card. On our PC a picture of 1440x860 with
  415 000 triangles takes about 3.4 ms with levels of detail; time grows with pixels and triangles.
- One fixed set of lights, one of them with shadows. No textures, no mirror images of other things.
- Millimetres, +Z up, a view angle of 0.6 radians. Things nearer than 10 mm to the eye are not drawn.
- See-through triangles are sorted whole; two that cross each other can show in the wrong order.
- Every triangle has its own corners in 32 bits, about 110 bytes each.

## Use it in another project

Blood takes a package by path only from inside the same workspace. So there are two ways:

- **In your workspace:** copy `lab_render` and `lab_geom` next to the folder of your program and name every folder in `workspace.blood`:

  ```blood
  Workspace {
      toolchain: "0.0.27"
      members: ["lab_render", "lab_geom", "app"]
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

GNU Affero General Public License, version 3, like OptoTable: see `LICENSE` in the top folder of the repository. The tone curve in `tone.blood` is a small sample of Tony McMapface by Tomasz
Stachowiak (MIT or Apache 2.0). Keep that note when you copy the folder.
