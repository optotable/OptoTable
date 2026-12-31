# Notes on Blood 0.0.27

What we met while this project was built on Windows 11 with LLVM 23.1.7 and Windows SDK 10.0.26100, and on Ubuntu 22.04.
Nothing here was posted to the Blood repository.

## Faults

### 1. `ui.desktop` (open and save dialogs) does not build

Smallest example, with `ui.desktop` as the only dependency:

```blood
namespace probe2

pub fn main() -> u8 {
    provide { ui.desktop.Host.Live } {
        try { let _ = ui.desktop.Host.open_url("https://example.org")? } catch { _ => return 1 }
    }
    0
}
```

`blood build` ends with `lld-link: error: undefined symbol: _Avx2WmemEnabled`, `_mm_cvtsi32_si128`,
`_mm256_loadu_si256` and more, all from `wmemchr`.

- **Cause.** `win/desktop_win.c` calls `wmemchr`. SDK 26100 has that function as inline code with vector
  intrinsics in `wchar.h`. The LLVM folder on this PC has only `bin`, without clang's own headers, so the
  intrinsics become calls to functions that do not exist.
- **With clang's headers added** the package is refused before the build: "inline assembly keyword `__asm__` is
  not allowed on MSVC x86 targets". The word stands in clang's own `intrin.h`. The headers were taken out again.
- **What we do.** `lab_dialogs` is a copy of the package (MIT, licence kept). Its C file differs in one place: a
  loop in place of `wmemchr`. When a later Blood builds the example above, delete its C files and use `ui.desktop`.
  Its two files for macOS are unchanged. For Linux the package has none, so `linux.blood` was added.

### 2. `std.path.parent` does not know Windows paths

`std.path.parent("C:\\work\\a.txt")` gives an empty text, `std.path.parent("C:/work/a.txt")` gives `C:/work`.
`std.os.argv0_bytes` returns the first kind. We replace `\` with `/` first (`lab_catalog`, `lab_file`).

## Not faults, but good to know

- **`View.vp()` does not follow the window size.** Use `View.width()` and `View.height()`, or the window keeps
  its first layout after it is made larger.
- **`ui.canvas` holds at most 256 strokes and 128 filled triangles.** Large drawings are made as pixels and shown with
  `upload_external` and `View.image`.
- **There is no 3D scene with depth.** `lab_render/render.blood` draws the pixels itself.
- **Triangles have soft edges.** Two that meet show a thin line; the view cube draws a line over it.
- **`opacity` of a box does not reach the words in it.** Give the words a paler colour (`Color.scale_alpha`).
- **`View.text` can cut its last letters** when its size is not a whole number. `View.text_box` with a fixed width does not.
- **A disabled control without a click is a "group" for a screen reader,** not a button. Its words and "dimmed" are read.
- **`View.text` is as wide as its words.** For centred text use `View.text_box` with a fixed width.
- **A closure that captures something cannot be kept in a `let`.** Write a small private function.
- **`std.os.args()` has no program name in it.** That is in `std.os.argv0_bytes()`.
- **No icon and no file properties for a program on Windows.** Put them into the finished file; `scripts/package_windows.ps1` does. The window
  takes its icon from the program's icon number 1.
- **A program with a window opens a console too,** unless its package says `windows: Link { ld_flags: ["-Wl,/SUBSYSTEM:WINDOWS"] }`.
- **Programs need `vcruntime140.dll`,** which a new Windows does not have. It has to lie beside them.
- **Blood's start uses AVX before `main`,** so an old processor stops the program there. Only a C constructor comes earlier (`lab_pipe/old_processor.c`). Its price:
  Blood does not remember the test results of packages with a constructor and runs their tests each time.
- **`Fs.try_lock_path("a/b")` makes the file `a/.b.lock`** and leaves it there.
- **After a change of dependencies run `blood pkg lock`,** or the build is refused.

## Packages for others

- **A path cannot leave the workspace.** `Dep { source: .Path { path: "../../lab_step" } }` works between members of one
  `workspace.blood` only. From another workspace it ends with "does not resolve to a workspace member", and naming the folder
  in `members` with "is not inside the checkout".
- **Git works:** `source: .Git { url: "...", rev: "...", path: "lab_step" }` takes one folder of a repository, and with it the
  packages of that repository it needs. For a repository on the same disk set `BLOOD_PKG_ALLOW_LOCAL=1`, or the second
  package is refused.
- **A package from git gets only the rights that the program names.** `lab_render` draws on all cores, so its `Dep` needs
  `caps: [.Scheduler]`, and its own manifest must name it too. Inside one workspace nobody notices when it is missing.
- **A package from git that uses `ui`** needs `ui` as a dependency of the program too, as in `examples/one_window`, or a
  `Grant` in its `workspace.blood`.
- **A method of a `priv struct` is not found from another file** of the same package, with or without `priv` on the method:
  "no method `.next` on ...". Such structs have no word in front, which today means public. The READMEs name what is meant
  for others.

## Gaps in the window toolkit (`ui.kit`)

Met while the window was made to look like LabSetup. Each one is a limit, not a crash.

1. **The kit has its own colours only.** Every widget takes `ui.tokens.Theme`, which is dark or light, with a red
   accent. There is no way to hand it another accent or a high contrast theme:

   ```blood
   ui.kit.button(mut v, "save", "Save", ui.tokens.Theme.Dark, .Accent, Msg.Save)   // always red
   ```

   So `lab_widgets/widgets.blood` draws buttons, tabs and switches itself. From the kit we use only the state of menus
   (`ui.kit.MenuState`) and of messages (`ui.kit.ToastQueue`).
2. **Menus have no place and no mark.** `menu_with` and `popover` take no x and y, so a menu cannot open at the
   pointer, and a grey row shows neither its shortcut nor a word such as "planned". `lab_widgets/menu.blood` draws the menu.
3. **`View.system_symbol` knows only the Windows symbol font.** LabSetup has its own line icons, so
   `lab_widgets/icons.blood` draws their paths with `View.canvas_static`.
4. **No function for the title bar.** `WindowSpec` can put content into it (`toolbar: .Unified {}`), but nothing in
   `ui.app` says which places take a click and which ones move the window. Blood's own C code has that function,
   `blood_win_set_titlebar`; the small package `lab_frame` calls it. Delete `lab_frame` when `ui.app` can do it.
5. **See-through colours mix in linear light.** White at 6 % over a dark panel comes out much brighter than in other
   programs. `lab_widgets/theme.blood` mixes them first with `ui.Color.over_srgb` and uses solid colours.
6. **No space between letters on Windows.** LabSetup's small headings have some; `spaced` draws letter by letter.
7. **The window buttons are the toolkit's own.** They are 46 points wide, LabSetup's are 50.
8. **No "…" for long text.** `View.text` is cut or runs over its neighbour. `cut` in `lab_widgets/widgets.blood` measures
   and shortens it.
9. **Some signs from a substitute font are cut at the right,** because they are wider than measured:

   ```blood
   v.text("sign", "◯", st)   // the right edge is missing
   ```

   The lens sign is drawn as an icon.
10. **A window of 1440x860 opens maximised** on a screen of 1920x1080, although `initial_size` fits on it.
11. **F11 never reaches the program.** On Windows the toolkit takes this key and fills the screen, also when the
    program has its own row for it, and it does not tell the program:

    ```blood
    v.key(.F { n: 11 }, ui.Mods {}, Msg.Focus)   // works in a test with ui.Scene, not in a window
    ```

    So the program looks at the frame of its window (`lab_frame.Shell.window_long`) and switches Focus mode together
    with the full screen. Focus mode without the full screen is in the View menu.
12. **A `Down` answered with `.Send` in `on_input` takes the click away.** `on_click` on the same row, and on a button
    in the row, then does nothing. And `on_drag` ends without a click even when the pointer did not move. The rows of
    the scene list and of the library do their work in those handlers.
13. **The toolkit does not pass on dropped files.** `lab_frame/windows.blood` puts its own window procedure before the
    toolkit's (`SetWindowLongPtrW`), keeps the old one and the dropped files as window properties, and wakes the window.
    A callback for C must be named in the `ffi.symbols` of the package.
14. **A linear value (`TempDir`, `Channel`) must be used up on every path.** In tests: `defer dir.close_quiet()` at once.
15. **Lines of `canvas_static` stay under an overlay.** In a layer with `overlay: true` a stroke needs
    `StrokeStyle { caps: ui.canvas.STROKE_OVERLAY, .. }`, else it is drawn below the layer and cannot be seen. A test does
    not show this: the picture is there, only not visible.
16. **The SVG renderer leaves out `<text>` and `stroke-dasharray`.** Neither gives an error; the picture just lacks them.
    `lab_draw/letters.blood` and `dashes.blood` write outlines and short lines instead.
17. **No cross and no four arrows for the pointer.** `lab_frame.show_pointer` answers `WM_SETCURSOR` itself.
18. **The window is always painted through the slow graphics chip, on a see-through surface, one frame at a time.** Nothing of
    this can be chosen. Each large plain area costs time in every frame, also when something covers it. See PLAN.md, "How a picture reaches the screen".

## On Linux

Line numbers are those of Blood's `pkg/ui/linux` at v0.0.27.

1. **`upload_external` shows nothing.** `blood_ui_upload_external_pixels` is empty (`shell_linux.c:2585`), so the 3D view and the
   charts stayed blank, without an error. `ui.WindowHost.image` with the number of the external picture does reach the
   card (`wgpu_linux.c:950`); `lab_widgets.show_pixels` uses that on Linux. That is a function of the toolkit's C code, so a program
   from another workspace gives `lab_widgets` the right `allow_ffi: true`.
2. **Letters that a typeface lacks come only from "DejaVu Sans" and "Noto Sans"** (`text_linux.c:180`). Neither has Thai.
   `lab_widgets.fit` gives texts with Thai letters a typeface of the PC that has them. Other scripts stay empty boxes.
3. **No dropped files.** On X11 `lab_frame/x11.blood` answers the messages of the desktop (XDND) through a second connection. On Wayland that
   is not possible from outside the toolkit.
4. **No title bar on Wayland** unless the desktop draws one; GNOME does not. So the program asks for X11 when there is a
   `DISPLAY`. `LABSETUP_BLOOD_WAYLAND=1` leaves the choice to the toolkit.
5. **`ui.desktop` is a stub:** every call answers "unsupported". `lab_dialogs/linux.blood` starts zenity or kdialog. Blood has no D-Bus,
   which xdg-desktop-portal would need.
6. **`$ORIGIN` is refused in `ld_flags`,** so a program cannot find a library next to it. We link wgpu-native statically: take
   the shared one out of `/usr/local/lib`, or the linker prefers it.

## On macOS

Nothing was linked or run there; this was read in `pkg/ui/mac`. The toolkit does not pass on dropped files, and has neither
a cross nor four arrows for the pointer. Both need code of our own in Objective-C, which was not written because nobody could test it here.
