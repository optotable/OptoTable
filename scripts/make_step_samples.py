"""Writes the small STEP files in testdata/step. They are our own, made from plain numbers.

    python scripts/make_step_samples.py
"""
import math, os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "testdata", "step")
f = lambda x: (lambda s: s if "." in s or "e" in s else s + ".")(repr(round(float(x), 12))).replace("e", "E")


class Step:
    def __init__(self, length="(LENGTH_UNIT()NAMED_UNIT(*)SI_UNIT(.MILLI.,.METRE.))", angle="(NAMED_UNIT(*)PLANE_ANGLE_UNIT()SI_UNIT($,.RADIAN.))"):
        self.n, self.lines, self.v, self.e = 0, [], {}, {}
        l = self.unit(length); a = self.unit(angle)
        s = self.add("(NAMED_UNIT(*)SI_UNIT($,.STERADIAN.)SOLID_ANGLE_UNIT())")
        u = self.add(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-05),{l},'distance_accuracy_value','')")
        self.ctx = self.add(f"(GEOMETRIC_REPRESENTATION_CONTEXT(3)GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT(({u}))GLOBAL_UNIT_ASSIGNED_CONTEXT(({l},{a},{s}))REPRESENTATION_CONTEXT('',''))")
        self.app = self.add("APPLICATION_CONTEXT('automotive design')")
        self.pctx = self.add(f"PRODUCT_CONTEXT('',{self.app},'mechanical')")
        self.dctx = self.add(f"PRODUCT_DEFINITION_CONTEXT('part definition',{self.app},'design')")

    def unit(self, t): return t(self) if callable(t) else self.add(t)
    def add(self, t): self.n += 1; self.lines.append(f"#{self.n}={t};"); return f"#{self.n}"
    def ls(self, xs): return "(" + ",".join(xs) + ")"
    def pt(self, p): return self.add(f"CARTESIAN_POINT('',({','.join(f(x) for x in p)}))")
    def dr(self, p): return self.add(f"DIRECTION('',({','.join(f(x) for x in p)}))")
    def ax(self, o=(0, 0, 0), z=(0, 0, 1), x=(1, 0, 0)): return self.add(f"AXIS2_PLACEMENT_3D('',{self.pt(o)},{self.dr(z)},{self.dr(x)})")
    def vx(self, p):
        k = tuple(round(x, 9) for x in p)
        if k not in self.v: self.v[k] = self.add(f"VERTEX_POINT('',{self.pt(p)})")
        return self.v[k]
    def edge(self, a, b, c, same=True): return self.add(f"EDGE_CURVE('',{self.vx(a)},{self.vx(b)},{c},.{'T' if same else 'F'}.)")
    def seg(self, a, b):
        k = (tuple(round(x, 9) for x in a), tuple(round(x, 9) for x in b))
        if k in self.e: return self.e[k], True
        if k[::-1] in self.e: return self.e[k[::-1]], False
        d = [y - x for x, y in zip(a, b)]; l = math.hypot(*d)
        self.e[k] = self.edge(a, b, self.add(f"LINE('',{self.pt(a)},{self.add(f'VECTOR({chr(39)*2},{self.dr([x / l for x in d])},1.)')})"))
        return self.e[k], True
    def loop(self, es): return self.add(f"EDGE_LOOP('',{self.ls([self.add(f'ORIENTED_EDGE({chr(39)*2},*,*,{e},.{chr(84) if s else chr(70)}.)') for e, s in es])})")
    def poly(self, ps): return self.loop([self.seg(ps[i], ps[(i + 1) % len(ps)]) for i in range(len(ps))])
    def face(self, surf, loops, same=True, outer=True):
        bs = [self.add(f"{'FACE_OUTER_BOUND' if i == 0 and outer else 'FACE_BOUND'}('',{l},.T.)") for i, l in enumerate(loops)]
        return self.add(f"ADVANCED_FACE('',{self.ls(bs)},{surf},.{'T' if same else 'F'}.)")
    def plane(self, o, z, x): return self.add(f"PLANE('',{self.ax(o, z, x)})")
    def flat(self, ps, holes=()):
        """A flat face from its corners, against the clock's direction seen from outside."""
        a, b, c = ps[0], ps[1], ps[2]; u = [y - x for x, y in zip(a, b)]; v = [y - x for x, y in zip(b, c)]
        z = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        return self.face(self.plane(a, z, u), [self.poly(ps), *holes])
    def circle(self, o, r, z=(0, 0, 1), x=(1, 0, 0)):
        p = [a + r * b for a, b in zip(o, x)]
        return self.edge(p, p, self.add(f"CIRCLE('',{self.ax(o, z, x)},{f(r)})"))
    def solid(self, faces, kind="MANIFOLD_SOLID_BREP"): return self.add(f"{kind}('',{self.add(f'CLOSED_SHELL({chr(39)*2},{self.ls(faces)})')})")
    def shape(self, items, kind="ADVANCED_BREP_SHAPE_REPRESENTATION"): return self.add(f"{kind}('',{self.ls(items)},{self.ctx})")
    def product(self, name, rep):
        p = self.add(f"PRODUCT('{name}','{name}','',({self.pctx}))"); q = self.add(f"PRODUCT_DEFINITION_FORMATION('','',{p})")
        d = self.add(f"PRODUCT_DEFINITION('design','',{q},{self.dctx})"); s = self.add(f"PRODUCT_DEFINITION_SHAPE('','',{d})")
        self.add(f"SHAPE_DEFINITION_REPRESENTATION({s},{rep})"); return d
    def colour(self, item, rgb):
        c = self.add(f"COLOUR_RGB('',{','.join(f(x) for x in rgb)})"); c = self.add(f"FILL_AREA_STYLE_COLOUR('',{c})"); c = self.add(f"FILL_AREA_STYLE('',({c}))")
        c = self.add(f"SURFACE_STYLE_FILL_AREA({c})"); c = self.add(f"SURFACE_SIDE_STYLE('',({c}))"); c = self.add(f"SURFACE_STYLE_USAGE(.BOTH.,{c})")
        return self.add(f"STYLED_ITEM('',({self.add(f'PRESENTATION_STYLE_ASSIGNMENT(({c}))')}),{item})")
    def done(self, name, solids):
        self.product(name, self.shape([self.ax(), *solids])); self.save(name)
    def save(self, name, tail="ENDSEC;\nEND-ISO-10303-21;\n"):
        os.makedirs(OUT, exist_ok=True)
        head = f"ISO-10303-21;\nHEADER;\n/* made by scripts/make_step_samples.py */\nFILE_DESCRIPTION(('LabSetup test shape'),'2;1');\nFILE_NAME('{name}','',(''),(''),'','','');\nFILE_SCHEMA(('AUTOMOTIVE_DESIGN {{ 1 0 10303 214 1 1 1 1 }}'));\nENDSEC;\nDATA;\n"
        open(os.path.join(OUT, name + ".step"), "w", newline="\n").write(head + "\n".join(self.lines) + "\n" + tail)


def box(s, a, b, only=None):
    (x, y, z), (X, Y, Z) = a, b
    p = lambda i, j, k: (X if i else x, Y if j else y, Z if k else z)
    return [s.flat([p(0, 0, 0), p(0, 1, 0), p(1, 1, 0), p(1, 0, 0)]), s.flat([p(0, 0, 1), p(1, 0, 1), p(1, 1, 1), p(0, 1, 1)]),
            s.flat([p(0, 0, 0), p(1, 0, 0), p(1, 0, 1), p(0, 0, 1)]), s.flat([p(1, 0, 0), p(1, 1, 0), p(1, 1, 1), p(1, 0, 1)]),
            s.flat([p(1, 1, 0), p(0, 1, 0), p(0, 1, 1), p(1, 1, 1)]), s.flat([p(0, 1, 0), p(0, 0, 0), p(0, 0, 1), p(0, 1, 1)])]


def tube(s, r, h, seam, outward=True, c0=None, c1=None, o=(0, 0, 0)):
    """The round side of a cylinder, with a seam as most programs write it or with two free circles."""
    c0, c1 = c0 or s.circle(o, r), c1 or s.circle((o[0], o[1], o[2] + h), r)
    surf = s.add(f"CYLINDRICAL_SURFACE('',{s.ax(o)},{f(r)})")
    if seam:
        a, b = (o[0] + r, o[1], o[2]), (o[0] + r, o[1], o[2] + h); e = s.seg(a, b)
        es = [(c0, True), e, (c1, False), (e[0], not e[1])]
        return s.face(surf, [s.loop(es if outward else [(q, not w) for q, w in es[::-1]])], outward), c0, c1
    ls = [s.loop([(c0, outward)]), s.loop([(c1, not outward)])]
    return s.face(surf, ls, outward, False), c0, c1


def spline(s, pts, knots, mults, deg, weights=None):
    p = s.ls([s.pt(q) for q in pts]); m, k = "(" + ",".join(map(str, mults)) + ")", "(" + ",".join(map(f, knots)) + ")"
    if weights is None: return s.add(f"B_SPLINE_CURVE_WITH_KNOTS('',{deg},{p},.UNSPECIFIED.,.F.,.F.,{m},{k},.UNSPECIFIED.)")
    return s.add(f"(BOUNDED_CURVE()B_SPLINE_CURVE({deg},{p},.UNSPECIFIED.,.F.,.F.)B_SPLINE_CURVE_WITH_KNOTS({m},{k},.UNSPECIFIED.)CURVE()GEOMETRIC_REPRESENTATION_ITEM()RATIONAL_B_SPLINE_CURVE(({','.join(map(f, weights))}))REPRESENTATION_ITEM(''))")


def net(s, rows, ku, mu, kv, mv, du, dv, weights=None):
    p = s.ls([s.ls([s.pt(q) for q in r]) for r in rows]); L = lambda m: "(" + ",".join(m) + ")"
    k = f"{L(map(str, mu))},{L(map(str, mv))},{L(map(f, ku))},{L(map(f, kv))},.UNSPECIFIED."
    if weights is None: return s.add(f"B_SPLINE_SURFACE_WITH_KNOTS('',{du},{dv},{p},.UNSPECIFIED.,.F.,.F.,.F.,{k})")
    w = L(L(map(f, r)) for r in weights)
    return s.add(f"(BOUNDED_SURFACE()B_SPLINE_SURFACE({du},{dv},{p},.UNSPECIFIED.,.F.,.F.,.F.)B_SPLINE_SURFACE_WITH_KNOTS({k})GEOMETRIC_REPRESENTATION_ITEM()RATIONAL_B_SPLINE_SURFACE({w})REPRESENTATION_ITEM('')SURFACE())")


# A box of 40 x 20 x 10, one side red.
s = Step(); fs = box(s, (0, 0, 0), (40, 20, 10)); b = s.solid(fs)
s.colour(b, (0.5, 0.5, 0.5)); s.colour(fs[1], (1, 0, 0)); s.done("box", [b])

# A tube: radius 10, hole radius 4, height 30. The outside has a seam, the hole has none.
s = Step(); o, a0, a1 = tube(s, 10, 30, True); i, b0, b1 = tube(s, 4, 30, False, False)
s.done("tube", [s.solid([o, i, s.face(s.plane((0, 0, 0), (0, 0, -1), (1, 0, 0)), [s.loop([(a0, False)]), s.loop([(b0, True)])]), s.face(s.plane((0, 0, 30), (0, 0, 1), (1, 0, 0)), [s.loop([(a1, True)]), s.loop([(b1, False)])])])])

# A cone: radius 10, height 20, its tip given as a point, as Datakit writes it. Angles in degrees.
def degree(s):
    r = s.add("(NAMED_UNIT(*)PLANE_ANGLE_UNIT()SI_UNIT($,.RADIAN.))"); e = s.add("DIMENSIONAL_EXPONENTS(0.,0.,0.,0.,0.,0.,0.)")
    return s.add(f"(CONVERSION_BASED_UNIT('DEGREE',{s.add(f'PLANE_ANGLE_MEASURE_WITH_UNIT(PLANE_ANGLE_MEASURE({math.pi / 180!r}),{r})')})NAMED_UNIT({e})PLANE_ANGLE_UNIT())")
s = Step(angle=degree); c = s.circle((0, 0, 0), 10)
cone = s.add(f"CONICAL_SURFACE('',{s.ax((0, 0, 0), (0, 0, -1), (1, 0, 0))},10.,{f(math.degrees(math.atan(0.5)))})")
s.done("cone", [s.solid([s.face(cone, [s.loop([(c, True)]), s.add(f"VERTEX_LOOP('',{s.vx((0, 0, 20))})")]), s.face(s.plane((0, 0, 0), (0, 0, -1), (1, 0, 0)), [s.loop([(c, False)])])])])

# A quarter of a cone, whose outline runs through the tip.
s = Step(); t = (0, 0, 20); p, q = (10, 0, 0), (0, 10, 0); arc = s.edge(p, q, s.add(f"CIRCLE('',{s.ax()},10.)"))
cone = s.add(f"CONICAL_SURFACE('',{s.ax((0, 0, 0), (0, 0, 1), (1, 0, 0))},10.,{f(-math.atan(0.5))})")
cone = s.add(f"CONICAL_SURFACE('',{s.ax((0, 0, 0), (0, 0, -1), (1, 0, 0))},10.,{f(math.atan(0.5))})")
s.done("cone_quarter", [s.solid([s.face(cone, [s.loop([(arc, True), s.seg(q, t), s.seg(t, p)])]), s.face(s.plane((0, 0, 0), (0, 0, -1), (1, 0, 0)), [s.loop([s.seg((0, 0, 0), q), (arc, False), s.seg(p, (0, 0, 0))])]),
    s.flat([(0, 0, 0), p, t]), s.flat([(0, 0, 0), t, q])])])

# A ball of radius 10 without any edge, next to one with a seam from pole to pole.
s = Step(); b1 = s.solid([s.face(s.add(f"SPHERICAL_SURFACE('',{s.ax()},10.)"), [s.add(f"VERTEX_LOOP('',{s.vx((0, 0, -10))})")])])
m = s.edge((30, 0, -10), (30, 0, 10), s.add(f"CIRCLE('',{s.ax((30, 0, 0), (0, -1, 0), (1, 0, 0))},10.)"))
b2 = s.solid([s.face(s.add(f"SPHERICAL_SURFACE('',{s.ax((30, 0, 0))},10.)"), [s.loop([(m, True), (m, False)])])]); s.done("balls", [b1, b2])

# Half a ball of radius 10 with a cylinder bored into its flat side: radius 3, depth 5.
s = Step(); c = s.circle((0, 0, 0), 10); i, h0, h1 = tube(s, 3, 5, False, False)
s.done("half_ball", [s.solid([s.face(s.add(f"SPHERICAL_SURFACE('',{s.ax()},10.)"), [s.loop([(c, True)])]), s.face(s.plane((0, 0, 0), (0, 0, -1), (1, 0, 0)), [s.loop([(c, False)]), s.loop([(h0, True)])]), i, s.face(s.plane((0, 0, 5), (0, 0, -1), (1, 0, 0)), [s.loop([(h1, False)])])])])

# A ring: radius 20, thickness radius 5, with both seams. Next to it a quarter of such a ring.
s = Step(); T = lambda o: s.add(f"TOROIDAL_SURFACE('',{s.ax(o)},20.,5.)"); big = s.circle((0, 0, 0), 25); small = s.circle((20, 0, 0), 5, (0, -1, 0), (1, 0, 0))
r1 = s.solid([s.face(T((0, 0, 0)), [s.loop([(big, True), (small, True), (big, False), (small, False)])])])
o = (60, 0, 0); e0 = s.circle((80, 0, 0), 5, (0, -1, 0), (1, 0, 0)); e1 = s.circle((60, 20, 0), 5, (1, 0, 0), (0, 1, 0))
r2 = s.solid([s.face(T(o), [s.loop([(e0, False)]), s.loop([(e1, True)])]), s.face(s.plane((80, 0, 0), (0, -1, 0), (1, 0, 0)), [s.loop([(e0, True)])]), s.face(s.plane((60, 20, 0), (-1, 0, 0), (0, 1, 0)), [s.loop([(e1, False)])])])
s.done("rings", [r1, r2])

# A bar with a wavy top: a cubic spline pushed 15 mm along y.
for name, right in (("wave_wrong_side", False), ("wave", True)):   # the first one says the wrong side of its top
    s = Step(); P = [(0, 0, 10), (10, 0, 20), (20, 0, 0), (30, 0, 25), (40, 0, 10)]; Q = [(x, 15, z) for x, y, z in P]; k = ([0, 0.5, 1], [4, 1, 4], 3)
    w0, w1 = spline(s, P, *k), spline(s, Q, *k); e0, e1 = s.edge(P[0], P[-1], w0), s.edge(Q[0], Q[-1], w1); a, b, c, d = (0, 0, 0), (40, 0, 0), (40, 15, 0), (0, 15, 0)
    top = s.add(f"SURFACE_OF_LINEAR_EXTRUSION('',{w0},{s.add(f'VECTOR({chr(39)*2},{s.dr((0, 1, 0))},15.)')})")
    wave = lambda s, top, same: [s.face(top, [s.loop([(e0, True), s.seg(P[-1], Q[-1]), (e1, False), s.seg(Q[0], P[0])])], same), s.flat([a, d, c, b]), s.flat([b, c, Q[-1], P[-1]]), s.flat([d, a, P[0], Q[0]]),
        s.face(s.plane(a, (0, -1, 0), (1, 0, 0)), [s.loop([s.seg(a, b), s.seg(b, P[-1]), (e0, False), s.seg(P[0], a)])]), s.face(s.plane(d, (0, 1, 0), (1, 0, 0)), [s.loop([s.seg(c, d), s.seg(d, Q[0]), (e1, True), s.seg(Q[-1], c)])])]
    s.done(name, [s.solid(wave(s, top, right))])

# The same bar with the top as a spline surface.
s = Step(); w0, w1 = spline(s, P, *k), spline(s, Q, *k); e0, e1 = s.edge(P[0], P[-1], w0), s.edge(Q[0], Q[-1], w1)
s.done("wave_surface", [s.solid(wave(s, net(s, [[p, q] for p, q in zip(P, Q)], k[0], k[1], [0, 1], [2, 2], 3, 1), True))])

# A quarter of a cylinder, radius 10, height 30, its round side a rational spline surface with rational edges.
s = Step(); h = math.sqrt(0.5); A = [(10, 0, 0), (10, 10, 0), (0, 10, 0)]; B = [(x, y, 30) for x, y, z in A]; k = ([0, 1], [3, 3], 2)
e0, e1 = s.edge(A[0], A[2], spline(s, A, *k, [1, h, 1])), s.edge(B[0], B[2], spline(s, B, *k, [1, h, 1])); o, u = (0, 0, 0), (0, 0, 30)
r = net(s, [[p, q] for p, q in zip(A, B)], [0, 1], [3, 3], [0, 1], [2, 2], 2, 1, [[1, 1], [h, h], [1, 1]])
s.done("quarter_rational", [s.solid([s.face(r, [s.loop([(e0, True), s.seg(A[2], B[2]), (e1, False), s.seg(B[0], A[0])])]), s.flat([o, A[0], B[0], u]), s.flat([o, u, B[2], A[2]]),
    s.face(s.plane(o, (0, 0, -1), (1, 0, 0)), [s.loop([s.seg(o, A[2]), (e0, False), s.seg(A[0], o)])]), s.face(s.plane(u, (0, 0, 1), (1, 0, 0)), [s.loop([s.seg(u, B[0]), (e1, True), s.seg(B[2], u)])])])])

# A vase: a spline turned around z, closed by two flat faces. A straight line turned makes the hole in it.
s = Step(); V = [(10, 0, 0), (20, 0, 10), (4, 0, 20), (12, 0, 30)]; w = spline(s, V, [0, 1], [4, 4], 3); ax1 = s.add(f"AXIS1_PLACEMENT('',{s.pt((0, 0, 0))},{s.dr((0, 0, 1))})")
c0, c1, h0, h1 = s.circle((0, 0, 0), 10), s.circle((0, 0, 30), 12), s.circle((0, 0, 0), 3), s.circle((0, 0, 30), 5); m = s.edge(V[0], V[3], w)
ln = s.add(f"LINE('',{s.pt((3, 0, 0))},{s.add(f'VECTOR({chr(39)*2},{s.dr((2 / math.hypot(2, 30), 0, 30 / math.hypot(2, 30)))},1.)')})")
s.done("vase", [s.solid([s.face(s.add(f"SURFACE_OF_REVOLUTION('',{w},{ax1})"), [s.loop([(c0, True), (m, True), (c1, False), (m, False)])]), s.face(s.add(f"SURFACE_OF_REVOLUTION('',{ln},{ax1})"), [s.loop([(h0, False)]), s.loop([(h1, True)])], False),
    s.face(s.plane((0, 0, 0), (0, 0, -1), (1, 0, 0)), [s.loop([(c0, False)]), s.loop([(h0, True)])]), s.face(s.plane((0, 0, 30), (0, 0, 1), (1, 0, 0)), [s.loop([(c1, True)]), s.loop([(h1, False)])])])])

# A cylinder of radius 10 cut at 45 degrees: the cut is an ellipse. Height 20 in the middle.
s = Step(); c = s.circle((0, 0, 0), 10); d = math.sqrt(0.5); p = (10, 0, 30)
e = s.edge(p, p, s.add(f"ELLIPSE('',{s.ax((0, 0, 20), (-d, 0, d), (d, 0, d))},{f(10 / d)},10.)"))
s.done("slanted", [s.solid([s.face(s.add(f"CYLINDRICAL_SURFACE('',{s.ax()},10.)"), [s.loop([(c, True)]), s.loop([(e, False)])]), s.face(s.plane((0, 0, 0), (0, 0, -1), (1, 0, 0)), [s.loop([(c, False)])]), s.face(s.plane((0, 0, 20), (-d, 0, d), (d, 0, d)), [s.loop([(e, True)])])])])

# A plate of 60 x 40 x 5 with six round holes and a square one, written in inches.
def inch(s):
    e = s.add("DIMENSIONAL_EXPONENTS(1.,0.,0.,0.,0.,0.,0.)"); m = s.add("(LENGTH_UNIT()NAMED_UNIT(*)SI_UNIT(.MILLI.,.METRE.))")
    return s.add(f"(CONVERSION_BASED_UNIT('INCH',{s.add(f'LENGTH_MEASURE_WITH_UNIT(LENGTH_MEASURE(25.4),{m})')})LENGTH_UNIT()NAMED_UNIT({e}))")
s = Step(length=inch); I = 1 / 25.4; W, H, D = 60 * I, 40 * I, 5 * I; low, high, side = [], [], []
for x in (10, 30, 50):
    for y in (8, 32):
        t, c0, c1 = tube(s, 3 * I, D, x == 30, False, o=(x * I, y * I, 0)); side.append(t); low.append(s.loop([(c0, True)])); high.append(s.loop([(c1, False)]))
q = [(x * I, y * I) for x, y in ((25, 15), (35, 15), (35, 25), (25, 25))]
low.append(s.poly([(x, y, 0) for x, y in q])); high.append(s.poly([(x, y, D) for x, y in q[::-1]]))
for i in range(4): (x, y), (X, Y) = q[i], q[(i + 1) % 4]; side.append(s.flat([(X, Y, 0), (x, y, 0), (x, y, D), (X, Y, D)]))
C = [(0, 0), (W, 0), (W, H), (0, H)]
for i in range(4): (x, y), (X, Y) = C[i], C[(i + 1) % 4]; side.append(s.flat([(x, y, 0), (X, Y, 0), (X, Y, D), (x, y, D)]))
s.done("plate_inch", [s.solid(side + [s.flat([(x, y, 0) for x, y in C[::-1]], low), s.flat([(x, y, D) for x, y in C], high)])])

# A hollow box: 20 on each side, with an empty box of 10 inside.
s = Step(); a = s.add(f"CLOSED_SHELL('',{s.ls(box(s, (0, 0, 0), (20, 20, 20)))})"); b = s.add(f"CLOSED_SHELL('',{s.ls(box(s, (5, 5, 5), (15, 15, 15)))})")
s.done("hollow", [s.add(f"BREP_WITH_VOIDS('',{a},({s.add(f'ORIENTED_CLOSED_SHELL({chr(39)*2},*,{b},.F.)')}))")])

# An assembly: a bracket that uses the same box twice, once moved and once turned; and one box as a mapped item.
s = Step(); own = s.ax(); br = s.shape([own, s.solid(box(s, (0, 0, 0), (10, 20, 30)))]); part = s.product("Block", br)
places = [s.ax((100, 0, 0)), s.ax((0, 50, 0), (1, 0, 0), (0, 1, 0))]; pm = s.add(f"REPRESENTATION_MAP({own},{br})"); at = s.ax((0, 0, 200))
rep = s.shape([s.ax(), *places, s.add(f"MAPPED_ITEM('',{pm},{at})")], "SHAPE_REPRESENTATION"); whole = s.product("Two blocks", rep)
for i, p in enumerate(places):
    n = s.add(f"NEXT_ASSEMBLY_USAGE_OCCURRENCE('{i}','block {i}','',{whole},{part},$)"); d = s.add(f"PRODUCT_DEFINITION_SHAPE('','',{n})"); t = s.add(f"ITEM_DEFINED_TRANSFORMATION('','',{own},{p})")
    r = s.add(f"(REPRESENTATION_RELATIONSHIP('','',{br},{rep})REPRESENTATION_RELATIONSHIP_WITH_TRANSFORMATION({t})SHAPE_REPRESENTATION_RELATIONSHIP())"); s.add(f"CONTEXT_DEPENDENT_SHAPE_REPRESENTATION({r},{d})")
s.save("assembly")
print(len(os.listdir(OUT)), "files in", OUT)
