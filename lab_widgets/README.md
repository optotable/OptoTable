# lab_widgets: the look of a window

Buttons, switches, fields, menus, long lists, words under the pointer, line icons, a view cube, and three themes (dark, light,
high contrast) for programs with Blood's `ui`. The widgets keep no state: you give them what to show and get your own messages
back. Needs `ui` and `math`.

## Example

A window with a counter, a button and a theme switch. It is in `examples/one_window`.

`package.blood`:

```blood
Package {
    name: "one_window"
    version: "0.1.0"
    entry: "one_window.main"
    caps: [.Fs, .Env]
    deps: [
        Dep { name: "lab_widgets", source: .Path { path: "../../lab_widgets" }, allow_ffi: true }
        Dep { name: "ui", source: .Blood, allow_ffi: true, allow_callbacks: ["blood_ui_live_relayout_cb"] }
        Dep { name: "ui.app", source: .Blood, allow_ffi: true }
    ]
}
```

`main.blood`:

```blood
/// A window with a counter, a button and a theme switch.
namespace one_window

pub enum Msg { Add, Theme(str), Point { text: str, x: f32, y: f32 }, Unpoint }

/// Buttons send these two when the pointer rests on them and leaves them.
impl lab_widgets.Tips for Msg {
    fn point(text: str, x: f32, y: f32) -> Msg { .Point { text: text.clone(), x, y } }
    fn unpoint() -> Msg { .Unpoint }
}

pub struct State { count: u64 = 0, mode: lab_widgets.Mode = .Dark, tip: Option<(str, f32, f32)> = .None }

pub fn on(mut s: State, move m: Msg) {
    match m {
        .Add => s.count += 1
        .Theme(id) => s.mode = if id == "light" { .Light } else { .Dark }
        .Point { text, x, y } => s.tip = .Some((move text, x, y))
        .Unpoint => s.tip = .None
    }
}

pub fn draw(s: State, mut v: ui.View<Msg>) {
    let t = lab_widgets.look(s.mode)
    v.stack("root", ui.Box { style: v.style(ui.Style { bg: .Some(t.dock) }), w: .Fill, h: .Fill }) { mut v =>
        v.col("all", ui.Box { w: .Fill, h: .Fill, gap: 16.0, align: .Center, justify: .Center }) { mut v =>
            lab_widgets.ink_text(mut v, "count", "${s.count}", 40.0, lab_widgets.BOLD, t.text)
            lab_widgets.pill_w(mut v, "add", "Add one", t, true, 1, .Hug, "Counts up", .Add)
            lab_widgets.choice(mut v, "theme", t, [("dark", "Dark"), ("light", "Light")], if s.mode == .Light { "light" } else { "dark" }, 64.0) { id => .Theme(id.clone()) }
        }
        if s.tip is .Some(p) { lab_widgets.tip_bubble(mut v, t, p.0, p.1, p.2, v.width(), v.height()) }
    }
}

pub fn main() -> u8 {
    provide { std.sys.Host, ui.WindowHost } {
        let s = State {}
        let r = ui.app.Runner.open<ui.app.Main, Msg>()
        defer r.close()
        let font = match std.os.target() { .Windows => "${std.sys.Env.var_non_empty("WINDIR") ?? "C:/Windows"}/Fonts/segoeui.ttf", .MacOs => "/System/Library/Fonts/SFNS.ttf", _ => "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf" }
        for f in lab_widgets.FACES { r.font(f.0, font, f.1) }
        while r.next(mut s, { s, mut sh =>
            sh.window_with(ui.app.MAIN, "One window", ui.app.WindowSpec {
                kind: .Standard { initial_size: ui.Size { w: 420.0, h: 300.0 }, min: .None }
                theme: if s.mode == .Light { .Light } else { .Dark }
            })
        }, { _, s, mut v => draw(s, mut v) }, { mut s, move m, mut _c => on(mut s, move m) }) {}
        0
    }
}
```

A larger one with a 3D view and a view cube is in `examples/step_viewer`.

## What it offers

| Name | What it does |
|---|---|
| `Mode`, `look`, `Look`, `sky_of` | the colours of a theme; hand `look(mode)` to every widget |
| `FACES`, `REGULAR`, `MEDIUM`, `SEMIBOLD`, `BOLD` | the four weights of the text; register them before the first picture, as in the example |
| `Tips` | the two messages your message type must have, for the words that explain a button; `tip_bubble` shows them |
| `pill`, `pill_w`, `tool_button`, `round_button`, `act` | buttons, and `act` to make a button of anything |
| `choice`, `choices` | switches with two or more choices |
| `value_field`, `search_box` | a field that counts on Enter or when it is left, and one that works at once |
| `menu_titles`, `menu_sheet`, `same_key` | a menu bar, an open menu (also for a right click), and the keys of another keyboard for a shortcut |
| `long_list`, `edge` | a list of any length that makes only the rows that are seen; the edge of a panel to drag |
| `icon`, `shape`, `path_lines` | line icons by name (list in `icons.blood`), their paths, and paths as lines. An unknown name draws nothing |
| `ink_text`, `text_at`, `wrapped`, `spaced`, `cut`, `line_h`, `shared_widths`, `paint`, `clear`, `body`, `caption` | text and small helpers |
| `cube_faces`, `view_cube`, `cube_hit`, `CUBE` | the sides of a cube for a camera's `turn` and `tilt`, the cube drawn, and which way of looking a click on it means |
| `slot_image` | a picture made of pixels, for example by `lab_render` |

### Parameters

Every widget begins with `mut v: ui.View<Msg>`, and most go on with `key: str` (its name, different from its neighbours') and `t: Look`.
The table leaves out `v`. "`send`" makes your message from what happened.

| Call | What the parameters mean |
|---|---|
| `pill(key, label, t, enabled, tone, msg)` | `tone`: 0 plain, 1 blue (the main button), 2 red (deletes something). `msg` comes on a click |
| `pill_w(key, label, t, enabled, tone, w, tip, msg)` | the same with a width (`ui.Sizing`) and words under the pointer |
| `tool_button(key, label, t, active, ready, msg)` | `active`: switched on, blue; `ready`: can be clicked |
| `round_button(key, sign, label, t, size, pic, ready, msg)` | `sign`: name of the icon; `size` and `pic`: width of the button and of the icon |
| `act(ready, on, tip, msg)` | makes a button of the thing drawn just before |
| `choice(key, t, all, now, wide, send)` | `all`: pairs of id and words; `now`: the id that is on; `wide`: width of one choice; `send(id)` |
| `choices(key, t, all, lines, now, wide, compact, floating, off, send)` | also: small words under each choice, a low form, a form that floats with a shadow, pale |
| `value_field(key, label, text, t, f: FieldLook, send)` | `FieldLook` needs `face` (a `ui.Font`, for example `body()`) and `hint`; the rest has values. `send(FieldEvent)`: `Type(text)`, `Done` (Enter), `Drop` (Escape), `Leave` |
| `search_box(key, hint, text, t, w, h, middle, send)` | `middle`: the hint stands in the middle; `send(text)` for every letter |
| `menu_titles(t, names, open, send)` | call it **inside a `v.row`**: it puts the titles there one after the other. `open`: number of the open menu; `send(number)` |
| `menu_sheet(t, rows, lit, at: MenuPlace, send)` | `rows`: `MenuRow.Line`, `.Title(text)`, `.Item { label, keys, ready }`; `lit`: the row that the keys have reached; `send(MenuEvent)`: `Take(row)`, `Go(step)`, `Letter`, `Slide(off)`, `Away` |
| `same_key(k: ui.KeyIn) -> Vec<ui.KeyIn>` | the signs that this key gives with Shift, Caps Lock and the Thai keyboard |
| `long_list(key, t, w, h, heights, off, slide, body)` | `heights`: the height of every row. **Each row that `body(v, i)` draws must be exactly that high** (`h: .Fixed(heights[i])`), else rows lie wrong. `off`: how far it is moved; `slide(off)` gives the new number |
| `edge(key, t, place, send)` | `place`: which panel; `send(EdgeEvent)`: `Pull { x, y }`, `Reset` (double click), `Over(bool)` |
| `icon(key, name, size, ink)`, `shape(name) -> str`, `path_lines(path) -> Vec<(x0, y0, x1, y1)>` | |
| `ink_text(key, text, size, face, ink)` | `face`: `REGULAR`, `MEDIUM`, `SEMIBOLD` or `BOLD` |
| `text_at(key, text, x, y, size, face, ink)` | at a place of a `v.stack` |
| `wrapped(key, text, w, ink)`, `spaced(key, text, ink)`, `line_h(key, t)` | text in several lines, a caption, a thin line |
| `cut(text, font, room) -> str` | the text, with "…" when it is wider than `room` |
| `shared_widths(labels, room, gap) -> Vec<f32>` | widths for pills that fill a row |
| `cube_faces(turn, tilt, size) -> Vec<CubeFace>` | no `v`. `turn` and `tilt` in radians, as in `lab_render.Camera`; take `CUBE` as `size` |
| `cube_hit(faces, x, y) -> Option<(turn, tilt)>` | no `v`. The way of looking under this place of the cube |
| `view_cube(t, faces, lit, send)` | `lit`: what `cube_hit` gave; `send(CubeEvent)`: `Down`, `Move`, `Up` with `x` and `y`, `Leave` |
| `slot_image(key, w, h, slot)` | `slot`: the number that the pixels were given with `show_pixels(mut window, host, slot, rgba, wide, high)` |
| `tip_bubble(t, text, at_x, at_y, window_w, window_h)` | draw it last; text and place come from `Tips.point` |

```blood
v.row("menus", ui.Box { h: .Fixed(24.0) }) { mut v => lab_widgets.menu_titles(mut v, t, ["File", "Edit"], s.open, { i => .Menu(i) }) }
lab_widgets.long_list(mut v, "rows", t, 300.0, 400.0, Vec.filled(1000, 24.0f32), s.off, { y => .Slide(y) }) { mut v, i =>
    v.row("r$i", ui.Box { h: .Fixed(24.0) }) { mut v => lab_widgets.ink_text(mut v, "text", "Row $i", 13.0, lab_widgets.REGULAR, t.text) }
}
```

It goes well with two more packages of this repository, which it does not need: `lab_frame` (your own title bar, dropped files)
and `lab_dialogs` (open and save dialogs).

## Limits

- Tried on Windows 11 only.
- The colours are OptoTable's; there is no way to make an own theme but to fill a `Look` yourself.
- The numbers 16 to 19 for `ui.app.Runner.font` are taken.
- A field does not keep what is typed: do that in your state (`FieldEvent.Type`) until `Done` or `Leave`.
- `spaced` cuts text by bytes: use it for plain English letters only.
- A menu has no menus inside it.
- Gaps of Blood 0.0.27 on Windows that show through (more in `docs/BLOOD-NOTES.md` of OptoTable):
  - no space between letters (so `spaced` draws letter by letter), and no "…" for long text (so `cut` measures it);
  - see-through colours mix in linear light and come out too bright (so the themes hold mixed, solid colours);
  - some signs of a substitute font are cut at the right;
  - `F11` never reaches the program;
  - `View.vp()` does not follow the window size: use `View.width()` and `View.height()`;
  - a `Down` answered with `.Send` in `on_input` takes the click away from the same place;
  - lines of an icon stay under a layer with `overlay: true`.

## Use it in another project

Blood takes a package by path only from inside the same workspace. So there are two ways:

- **In your workspace:** copy `lab_widgets` next to the folder of your program and name every folder in `workspace.blood`:

  ```blood
  Workspace {
      toolchain: "0.0.27"
      members: ["lab_widgets", "app"]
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

GNU Affero General Public License, version 3, like OptoTable: see `LICENSE` in the top folder of the repository. The icons come from OptoTable. No typeface is in this package.
