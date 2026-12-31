# lab_geom: polygons and meshes

What `lab_step` and `lab_render` share, in Blood with `math` only: `Mesh` (points that triangles share) and `TriMesh` (each triangle
with its own corners), boxes, cylinders and extruded outlines, cutting polygons into triangles, rounded corners, walls with
openings, and `levels_of`, which makes a mesh coarser in steps.

`examples/one_picture` uses it to make two shapes. Lengths are in millimetres; polygons must not cross themselves
(`validate_simple_polygon` tells).

## Parameters and results

```blood
Mesh { points: Vec<math.DVec3>, normals: Vec<math.DVec3>, corners: Vec<u32> }        // three corners, numbers of points, for each triangle
Mesh.triangle_count() -> u64
Mesh.bounds() -> (lowest, highest)
TriMesh { points, normals, corners }           // three points and three `corners` (directions) and one normal for each triangle
TriMesh.triangle_count() -> u64
TriMesh.tri(a, b, c), .quad(a, b, c, d)        // counter-clockwise seen from outside
TriMesh.round_tri(a, b, c, na, nb, nc)         // with the direction of the surface at each corner
TriMesh.append(other: TriMesh, position: math.DVec3, rotation: math.DQuat)

box_mesh(size: math.DVec3) -> TriMesh                                  // its middle is at 0
cylinder_mesh(radius: f64, length: f64, sides: u64) -> TriMesh         // along z, its middle at 0; 32 sides look round
extrude(outline: [math.DVec2], z0: f64, z1: f64) -> TriMesh
reduce_mesh(mesh: Mesh, triangles: u64) -> Mesh                        // at most that many, but never below 12
levels_of(parts: [(u64, Mesh)]) -> Vec<Vec<(u64, Mesh)>>               // all, a quarter and a twentieth; the numbers stay

signed_area(points) -> f64                     // above 0: counter-clockwise
bounds(points) -> (lowest, highest)
validate_simple_polygon(points, limits: PolygonLimits)  fails PolygonError   // its text goes on after "The outline"
triangulate(points) -> Vec<u32>                // three numbers of points for each triangle
interior_angle(points, corner: u64) -> f64     // radians
outward_normal(points, edge: u64) -> math.DVec2
point_in_polygon(points, p) -> bool
distance_to_segment(a, b, p), distance_to_boundary(points, p), distance_to_region(points, p) -> f64      // the last is 0 inside
normalize_angle(radians: f64) -> f64           // above -pi, up to pi
flatten_fillets(corners: [FilletCorner], tolerance: f64, max_points: u64, limits: PolygonLimits) -> Vec<math.DVec2>  fails FilletError

wall_meshes(outline: [math.DVec2], height: f64, thickness: f64, holes: [WallHole]) -> Vec<WallBody>
opening_limits(inner, thickness: f64, wall: u64, min_jamb: f64) -> (from, to)       // where an opening may be, along the wall
outer_span(inner, thickness: f64, wall: u64) -> (from, to)
WallHole { wall: u64, offset: f64, width: f64, sill: f64, height: f64 }             // wall i goes from corner i to the next
```

`points`, `inner` and `outline` are `[math.DVec2]`: the corners in order, without the first one again at the end.

## Licence

GNU Affero General Public License, version 3, like OptoTable: see `LICENSE` in the top folder of the repository.
