"""Rule predicates + geometry checks for the merged kit. Cards use 100x100 coords, y down."""
import math

def bbox(s):
    k, solid, x, y, d = s
    if k == 't':
        return (x - d * 0.56, y - d * 0.52, x + d * 0.56, y + d * 0.42)
    if k == 'star':
        return (x - d * 0.53, y - d * 0.56, x + d * 0.53, y + d * 0.45)
    r = d / 2 * (0.9 if k == 's' else 1.0)
    return (x - r, y - r, x + r, y + r)

def poly(s, n=180):
    """Approximate shape outline as polygon points."""
    k, solid, x, y, d = s
    if k == 'c':
        r = d / 2
        return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    if k == 's':
        h = d * 0.9 / 2
        pts = []
        m = n // 4
        for i in range(m): pts.append((x - h + 2 * h * i / m, y - h))
        for i in range(m): pts.append((x + h, y - h + 2 * h * i / m))
        for i in range(m): pts.append((x + h - 2 * h * i / m, y + h))
        for i in range(m): pts.append((x - h, y + h - 2 * h * i / m))
        return pts
    if k == 't':
        a = d * 1.08
        return [(x, y - a * 0.52), (x - a * 0.56, y + a * 0.42), (x + a * 0.56, y + a * 0.42)]
    if k == 'star':
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = d / 2 * 1.12 if i % 2 == 0 else d / 2 * 1.12 * 0.42
            pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang) - d * 0.03))
        return pts

def inside_poly(pt, pg):
    x, y = pt; c = False
    for i in range(len(pg)):
        x1, y1 = pg[i]; x2, y2 = pg[(i + 1) % len(pg)]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xi: c = not c
    return c

def seg_int(p1, p2, p3, p4):
    def o(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1 = o(p3, p4, p1); d2 = o(p3, p4, p2); d3 = o(p1, p2, p3); d4 = o(p1, p2, p4)
    return ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0))

def outlines_cross(a, b):
    pa, pb = poly(a), poly(b)
    for i in range(len(pa)):
        for j in range(len(pb)):
            if seg_int(pa[i], pa[(i + 1) % len(pa)], pb[j], pb[(j + 1) % len(pb)]): return True
    return False

def a_inside_b(a, b):
    """a lies wholly inside b (b must be hollow to see it; still geometric)."""
    return all(inside_poly(p, poly(b)) for p in poly(a))

def overlap_area(a, b):
    pa, pb = poly(a), poly(b)
    return outlines_cross(a, b) or a_inside_b(a, b) or a_inside_b(b, a)

def contained(card):
    for i, a in enumerate(card):
        for j, b in enumerate(card):
            if i != j and a_inside_b(a, b): return True
    return False

def overlaps(card):
    for i in range(len(card)):
        for j in range(i + 1, len(card)):
            if overlap_area(card[i], card[j]): return True
    return False

def mirror(card, tol=2.0):
    used = set()
    for i, s in enumerate(card):
        k, solid, x, y, d = s
        mx = 100 - x
        found = False
        for j, t in enumerate(card):
            if j in used: continue
            if t[0] == k and t[1] == solid and abs(t[4] - d) < 0.5 and abs(t[2] - mx) <= tol and abs(t[3] - y) <= tol:
                used.add(j); found = True; break
        if not found: return False
    return True

RULES = {
 'C1': lambda c: any(s[0] == 't' for s in c),
 'C4': lambda c: len(c) == 3,
 'C3': lambda c: len(set(s[0] for s in c)) == 1,
 'C6': lambda c: max(c, key=lambda s: s[4])[1] == 1,
 'C2': contained,
 'C5': mirror,
 'C7': lambda c: sum(1 for s in c if s[1]) > sum(1 for s in c if not s[1]),
 'C8': overlaps,
 'C9': lambda c: [s for s in c if s[0] == 'c'][0][3] < [s for s in c if s[0] == 's'][0][3],
 'C10': lambda c: sum(1 for s in c if s[1]) == 1,
 'GD7': lambda c: len(c) == 3 and c[0][0] == c[2][0],
}
