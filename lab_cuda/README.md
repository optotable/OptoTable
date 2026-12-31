# lab_cuda: the 3D pictures of lab_render, drawn by an NVIDIA card

`lab_cuda.Card` draws the scenes of [lab_render](../lab_render/README.md) with the same rules as `lab_render.Painter`, and gives the
same picture: on our card every pixel is equal. It uses the driver alone (CUDA Driver API). To build a program with it you need neither
the CUDA toolkit nor a card; `nvcuda.dll` is looked for when the program runs, only in Windows' System32 folder. A PC without
it can start the program and gets an error with words from `open`.

## Example

```blood
/// Draws with the card when there is one, and else with the processor.
fn picture(s: lab_render.Scene, shot: lab_render.Shot) -> Vec<u8> needs { std.tasks.Tasks, lab_cuda.Driver } {
    try {
        let card = lab_cuda.open()?                  // once; keep it for all pictures
        defer card.close()
        card.draw(s, s.portrait(), shot, 1, [], [])?
        card.pixels.clone()
    } catch { lab_cuda.CardError { .. } => {
        let p = lab_render.Painter {}
        p.draw(s, s.portrait(), shot, 1, [], [])
        p.pixels.clone()
    } }
}

pub fn main() {
    // Addresses are called, so the program itself has to allow it.
    provide { std.Unsafe } { provide { std.sys.Host, std.tasks.PoolTasks, lab_cuda.Dll, lab_cuda.Cuda, lab_cuda.Driver.Live } { .. } }
}
```

`package.blood` of the program needs `ffi: Ffi {}` (for `std.Unsafe`; no C code) and

```blood
Dep { name: "lab_render", source: .Path { path: "../lab_render" }, caps: [.Scheduler] }
Dep { name: "lab_cuda", source: .Path { path: "../lab_cuda" }, caps: [.Scheduler], allow_ffi: true }
```

## What it offers

| Name | What it does |
|---|---|
| `open() -> Card` | takes the first NVIDIA card. About 0.1 s, and up to 1 s the first time ever, because the driver then translates the code |
| `Card.draw(scene, camera, shot, rev, selected, marked)` | as `Painter.draw`; the picture is in `Card.pixels` |
| `Card.close()` | gives everything back. A second call does no harm |
| `Card.name`, `Card.sent`, `Card.drawn` | the card's name, the faces that were sent for the last picture, and the triangles it was made of |
| `CardError { text, code }` | what went wrong, in words and as the driver's number. After an error close the card and draw with `Painter` |
| `Driver` | the calls of the driver as a service. `Driver.Live` is the real one; a test can put another in its place |

- `rev` has to change when the scene does. The scene stays on the card. After a change only the stretches that `Scene.changed` named are sent
  (`add_mesh` and `add_model` do that by themselves); when none was named, the whole scene is sent.
- A card may be opened in one thread and used in another, but not in two at the same time.

## How it draws

`kernels.c` has the 13 small programs that run on the card. It is the only code here that is not Blood. `scripts/build_kernels.py` turns it into
`kernels_ptx.blood` with clang (LLVM 23.1.7, target nvptx64). After a change of `kernels.c` run it; a test compares
the fingerprint of the file, and `--check` makes the code again and compares all of it.

1. `gather` puts the faces on the page, leaves out what is not seen, and cuts large ones into blocks of 16 rows.
2. `small` and `large` find the nearest face for each look into a pixel: a 64-bit maximum of nearness and face number, so that of two equally near
   faces the first of the scene wins, as on the processor.
3. `paint` lights each pixel, with holes, zones and shadows, and lays what is see-through over it, farthest first. The order comes from
   the processor, and each tile of 32 pixels has its own list.
4. `mark`, `outline` and `hide_...` draw the outlines. `dark...` make the shadow picture when the scene changed.

The card uses only `+ - * /` and roots, each rounded by itself, in the order of `render.blood`. That is why the pictures are equal; **who
changes one of the two files has to change the other.** What does not depend on a pixel is not here twice: `lab_render/plan.blood`
has it for both.

## Limits

- An NVIDIA card from the GTX 16 and RTX 20 series on (`sm_75`) with a driver that has CUDA. Tried on one card only: GeForce RTX 4050 Laptop,
  driver 621.01. Another card should give the same picture, because the rules for these operations are fixed (IEEE 754), but that was not tried.
- Windows only; elsewhere `open` finds no driver.
- The first card is taken; there is no choice between several.
- The scene has to fit in the card: 108 bytes a triangle, and 32 bytes a pixel for four looks. When it does not, the error is "out of memory".
- An open card stays awake. Close it when nothing was drawn for a while; to open it again takes 0.1 s.
- The limits of `lab_render` count here too: one fixed set of lights, no textures.

## Licence

GNU Affero General Public License, version 3, like OptoTable: see `LICENSE` in the top folder of the repository.
