"""Cairnwell Process Works. Original fictional A3 training drawings."""
from pathlib import Path
from math import cos, sin, pi, hypot, degrees, atan2
import csv
import sys
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.colors import HexColor as C
from reportlab.pdfbase.pdfmetrics import stringWidth as sw
ink = '#102b3e'
navy = '#103950'
teal = '#007875'
cyan = '#d7f0ee'
grey = '#567080'
pale = '#eef4f7'
line = '#a2b6bd'
white = '#ffffff'
E = (0.8660254, -0.5)
S = (0.8660254, 0.5)
U = (0, 1)
vectors = {'E': (1, 0, 0), 'S': (0, -1, 0), 'U': (0, 0, 1), 'D': (0, 0, -1)}


def proj(q):
    x, y, z = q
    return (0.8660254 * (x - y), -0.5 * (x + y) + z)


def plus(a, b, t=1):
    return tuple((x + y * t for x, y in zip(a, b)))
offset = plus


def diff(a, b):
    return plus(a, b, -1)


def half(a, b):
    return plus(a, diff(b, a), 0.5)


def norm(v):
    return hypot(*v)


def unit(v):
    return (v[0] / norm(v), v[1] / norm(v))


def perp(v):
    return (-v[1], v[0])


def L(a, b, w=1, col=ink, dash=None):
    c.setStrokeColor(C(col))
    c.setLineWidth(w)
    c.setDash(dash or [])
    c.line(*a, *b)
    c.setDash([])


def poly(points, fill=white, stroke=ink, w=1.1):
    p = c.beginPath()
    p.moveTo(*points[0])
    for pt in points[1:]:
        p.lineTo(*pt)
    p.close()
    if fill:
        c.setFillColor(C(fill))
    if stroke:
        c.setStrokeColor(C(stroke))
        c.setLineWidth(w)
    c.drawPath(p, stroke=int(bool(stroke)), fill=int(bool(fill)))


def box(x, y, w, h, bg=None, edge=None, lw=0.7):
    poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], bg, edge, lw)


def T(x, y, s, fs=9, ff='Helvetica', co=ink, align=0, limit=None):
    s = str(s)
    if limit and sw(s, ff, fs) > limit:
        fs *= limit / sw(s, ff, fs)
    c.setFont(ff, fs)
    c.setFillColor(C(co))
    c.drawString(x - align * sw(s, ff, fs), y, s)


def dot(p, r=2.4, bg=ink, bd=ink, lw=1):
    c.setFillColor(C(bg))
    c.setStrokeColor(C(bd))
    c.setLineWidth(lw)
    c.circle(*p, r, fill=1, stroke=1)


def arrow(a, v, d=8, col=ink):
    v = unit(v)
    z = perp(v)
    b = plus(a, v, -d)
    poly([a, plus(b, z, 0.26 * d), plus(b, z, -0.26 * d)], col, None)


def badge(p, s, fs=8.7, co=ink, bg=white, edge=None):
    w = sw(s, 'Helvetica-Bold', fs) + 8
    box(p[0] - w / 2, p[1] - fs * 0.79, w, fs * 1.58, bg, edge)
    T(p[0], p[1] - fs * 0.35, s, fs, 'Helvetica-Bold', co, 0.5)


def dim(a, b, offset, key, val):
    u = unit(diff(b, a))
    v = perp(u)
    t = plus(a, v, offset)
    z = plus(b, v, offset)
    for p, q in [(a, t), (b, z)]:
        L(plus(p, v, 4 if offset > 0 else -4), plus(q, v, 4 if offset > 0 else -4), 0.62, grey)
    L(t, z, 0.76, teal)
    arrow(z, u, 6, teal)
    arrow(t, (-u[0], -u[1]), 6, teal)
    ang = degrees(atan2(u[1], u[0]))
    if ang > 90:
        ang -= 180
    if ang < -90:
        ang += 180
    c.saveState()
    c.translate(*half(t, z))
    c.rotate(ang)
    badge((0, 0), '%s  %s' % (key, val), 9.3, teal)
    c.restoreState()


def header(y, s):
    box(833, y, 335, 22, navy)
    T(845, y + 7, s, 9, 'Helvetica-Bold', white)


def table(y, labels, xs):
    box(833, y, 335, 19, pale)
    for s, x in zip(labels, xs):
        T(x, y + 6, s, 8, 'Helvetica-Bold', grey)


def start(d):
    """Draw the common A3 border, title block, parts list and measurement schedule."""
    global c
    c = Canvas(
        str(out / 'drawings' / (d['id'] + '.pdf')),
        pagesize=landscape(A3),
        pageCompression=1,
        invariant=True
    )
    c.setTitle(d['id'] + ' | ' + d['title'])
    c.setAuthor('Cairnwell Process Works | Fictional design study')
    c.setLineJoin(1)
    c.setLineCap(1)
    box(22, 22, 1146, 797, None, ink, 1.25)
    for n in range(8):
        x = 22 + n * 143.25
        for y in [10, 824]:
            T(x + 71.6, y, n + 1, 7, 'Helvetica', grey, 0.5)
        if n:
            for y in [12, 819]:
                L((x, y), (x, y + 10), 0.6, grey)
    for n in range(5):
        for x in [11, 1179]:
            T(x, 22 + (n + 0.5) * 159.4, chr(69 - n), 7.4, 'Helvetica', grey, 0.5)
    box(22, 768, 811, 51, pale)
    T(38, 798, 'CAIRNWELL   /   PROCESS WORKS', 10, 'Helvetica-Bold', teal)
    T(38, 778, d['title'], 15, 'Helvetica-Bold', ink, limit=545)
    T(814, 796, d['tag'], 13, 'Courier-Bold', ink, 1)
    T(814, 779, d['service'], 9, 'Helvetica', grey, 1)
    for y in (768, 222, 115):
        L((22, y), (833, y), 0.9)
    L((833, 22), (833, 819), 1)
    p = (90, 688)
    for u, k in [((-S[0], -S[1]), 'N'), (E, 'E'), (U, 'Z')]:
        e = plus(p, u, 33)
        L(p, e, 1.2, teal)
        arrow(e, u, 6, teal)
        x, y = plus(p, u, 45)
        T(x, y - 3, k, 9, 'Helvetica-Bold', teal, 0.5)
    T(812, 748, 'ISOMETRIC    /    NTS', 8, 'Helvetica-Bold', grey, 1)
    box(22, 199, 811, 23, navy)
    T(36, 207, 'SETTING OUT     /     ' + d['setting'], 9, 'Helvetica-Bold', white)
    T(817, 207, 'EASTING   /   NORTHING   /   ELEVATION     [ mm ]', 8.4, 'Helvetica-Bold', white, 1)
    header(797, '01    /    MATERIAL AND COMPONENT SCHEDULE')
    table(778, ['ITEM', 'DESCRIPTION', 'SIZE / TYPE', 'QTY'], [844, 878, 1050, 1133])
    for i, (name, size, q) in enumerate(d['bom']):
        y = 761 - i * 20
        T(844, y, '%02d' % (i + 1), 9, 'Courier-Bold', teal)
        T(878, y, name, 9.4, limit=163)
        T(1050, y, size, 9, 'Helvetica', ink, limit=76)
        T(1155, y, q, 9, 'Courier-Bold', ink, 1)
        L((839, y - 6), (1161, y - 6), 0.4, line)
    header(607, '02    /    DRAWING DIMENSIONS     [ mm ]')
    table(588, ['KEY', 'CHARACTERISTIC', 'VALUE'], [844, 885, 1121])
    for i, ((k, label, target, tol), v) in enumerate(zip(d['spec'], d['values'])):
        y = 571 - i * 19
        T(844, y, k, 9.4, 'Courier-Bold', teal)
        T(885, y, label, 9.4, limit=209)
        T(1155, y, v, 10, 'Courier-Bold', ink, 1)
        L((840, y - 5), (1161, y - 5), 0.4, line)
    header(372, '03    /    DRAWING BASIS')
    for i, (lab, v) in enumerate(d['basis']):
        y = 353 - 20 * i
        T(845, y, lab, 8.3, 'Helvetica-Bold', grey)
        T(955, y, v, 9.3, limit=201)
    header(257, '04    /    INTERPRETATION')
    for i, s in enumerate(d['notes'] + [
        'Dimensions in mm. Do not scale from this sheet.',
        'Only the numbered characteristics are benchmarked.',
        'Fictional training data. No fabrication or design approval.'
    ]):
        T(845, 237 - 16 * i, s, 9.4, 'Helvetica', ink, limit=308)
    L((833, 115), (1168, 115))
    for x in [265, 604, 833, 1082]:
        L((x, 22), (x, 115), 0.8)
    for x, l, v, sub in [
        (36, 'ISSUING ORGANISATION', 'Cairnwell Process Works', 'Fictional engineering company'),
        (
            279,
            'PROJECT  /  CW-47',
            'Northbank Water Recovery Works',
            'Utilities building   /   Area 04   /   Training issue'
        ),
        (617, 'DOCUMENT STATUS', 'BENCHMARK ONLY', 'No site or procurement use'),
        (846, 'DRAWING NUMBER', d['id'], 'Rev A    /    Sheet 1 of 1    /    A3'),
        (1094, 'SCALE', 'NTS', 'mm')
    ]:
        T(x, 99, l, 8, 'Helvetica-Bold', grey)
        T(x, 79, v, 12 if x != 846 else 14, 'Helvetica-Bold', ink)
        T(x, 62, sub, 8.8, 'Helvetica', grey)
    L((22, 50), (1168, 50))
    for x, s in [
        (36, 'A    |    28 DEC 2026    |    First training issue'),
        (279, 'Dataset CW-47    /    Control schedule B01    /    Synthetic values'),
        (617, 'Prepared by   CPW Digital Engineering'),
        (846, 'DISCIPLINE    /    ' + d['family'].upper()),
        (1094, 'ISSUE A')
    ]:
        T(x, 33, s, 8.5, 'Helvetica-Bold', teal)


def setting(items):
    w = 811 / len(items)
    for i, (tag, p) in enumerate(items):
        x = 22 + w * i
        if i:
            L((x, 115), (x, 199), 0.65, line)
        T(x + 12, 181, tag, 9, 'Helvetica-Bold', teal, limit=w - 22)
        for j, (key, v) in enumerate(zip(('E', 'N', 'EL'), p)):
            T(x + 12, 164 - 16 * j, key, 8.1, 'Helvetica-Bold', grey)
            T(x + w - 11, 164 - 16 * j, '%d' % v, 9.1, 'Courier', ink, 1)


def schema(fam, num, title, tag, service, spec, edits, bom, basis, notes, settingtext):
    """Nominals and tolerances define B01. Edits are one-based deltas applied only to the PDF."""
    sp = [('D%02d' % (i + 1), l, t, a) for i, (l, t, a) in enumerate(spec)]
    return dict(
        family=fam,
        id='CW47-' + fam[:3].upper() + '-%03d' % num,
        tag=tag,
        title=title,
        service=service,
        spec=sp,
        values=[t + edits.get(i + 1, 0) for i, (_, _, t, _) in enumerate(sp)],
        bom=bom,
        basis=basis,
        notes=notes,
        setting=settingtext
    )


def finish(d):
    """Store the controls and answer key separately from the printed schedule."""
    c.showPage()
    c.save()
    for (k, l, t, tol), v in zip(d['spec'], d['values']):
        baseline.append([d['id'], d['family'], k, l, 'mm', t, tol, tol])
        expected.append([d['id'], k, v, 'FLAG' if abs(v - t) > tol else 'PASS'])
    index.append([d['id'], d['family'], d['title'], d['tag'], d['service']])


def drawflange(pt, u, r=10):
    n = perp(u)
    for j in [-2, 2]:
        L(plus(plus(pt, u, j), n, -r), plus(plus(pt, u, j), n, r), 1.75)


def duct(a, b, axis, width, height, scale):
    d = diff(b, a)
    u, v = (S, U) if axis == 'E' else (E, U) if axis == 'S' else (E, S)
    w = scale * width / 2
    h = scale * height / 2

    def outline(p):
        return [plus(plus(p, u, j * w), v, k * h) for j, k in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    first, last = (outline(a), outline(b))

    def hull(ps):
        pts = sorted(ps)

        def build(rows):
            q = []
            for p in rows:
                while len(q) >= 2 and (q[-1][0] - q[-2][0]) * (p[1] - q[-2][1]) - (q[-1][1] - q[-2][1]) * (p[0] - q[-2][0]) <= 0:
                    q.pop()
                q.append(p)
            return q
        return build(pts)[:-1] + build(pts[::-1])[:-1]
    poly(hull(first + last), '#deeff3', ink, 1.2)
    L(first[2], last[2], 0.95, grey)
    for s in (0, 0.06, 0.94, 1):
        poly(outline(plus(a, d, s)), None, ink, 0.74)
    L(a, b, 0.7, teal, [7, 3, 1, 3])


def valve(a, b, kind):
    u = unit(diff(b, a))
    v = perp(u)
    m = half(a, b)
    for p in (a, b):
        drawflange(p, u, 13)
    l, r = (plus(m, u, -22), plus(m, u, 22))
    L(a, l, 3)
    L(r, b, 3)
    for k, lft in enumerate([l, r]):
        poly([plus(lft, v, 12), m, plus(lft, v, -12)], white if k else cyan, ink, 1.6)
    if kind == 'Globe':
        dot(m, 6, ink)
    elif kind == 'Ball':
        dot(m, 8, white)
        L(plus(m, u, -5), plus(m, u, 5), 1.8)
    elif kind == 'Check':
        L(plus(m, v, -11), plus(plus(m, u, 9), v, 11), 2.8)
        dot(plus(plus(m, u, 9), v, 11), 2)
    elif kind == 'Butterfly':
        L(plus(m, v, -11), plus(m, v, 11), 3.6)
    if kind != 'Check':
        L(m, plus(m, U, 29), 2)
        z = plus(m, U, 29)
        if kind in ('Ball', 'Butterfly'):
            L(plus(z, E, -3), plus(z, E, 28), 3.5, teal)
        else:
            c.setStrokeColor(C(ink))
            c.setLineWidth(1.6)
            c.ellipse(z[0] - 15, z[1] - 5, z[0] + 15, z[1] + 5)
            L(plus(z, (1, 0), -14), plus(z, (1, 0), 14), 0.75)
    else:
        z = plus(m, U, 24)
        L(plus(z, u, -11), plus(z, u, 12), 1.5)
        arrow(plus(z, u, 15), u, 7)


def segdist(p, a, b):
    d = diff(b, a)
    t = max(0, min(1, sum((i * j for i, j in zip(diff(p, a), d))) / max(1, norm(d) ** 2)))
    return norm(diff(p, plus(a, d, t)))


def route(d, dirs, nn, wh=None, kind=None):
    """Project centreline stations to the drawing plane and place dimensions clear of symbols."""
    start(d)
    n = len(dirs)
    pts = [(12400 + nn * 800, 36500 + nn * 660, 4200 + nn % 5 * 300)]
    for axis, v in zip(dirs, d['values']):
        pts.append(offset(pts[-1], vectors[axis], v))
    setting([
        ('P%d' % i + ((' / IN' if i == 0 else ' / OUT') if i in (0, n) else ''), pt) for i,
        pt in enumerate(pts)
    ])
    xy = [proj(p) for p in pts]
    # Valve symbols need minimum printable spans on these not-to-scale views.
    if kind:
        xy = [(0, 0)]
        for j, k in enumerate(dirs):
            xy.append(plus(xy[-1], proj(vectors[k]), [172, 95, 162, 189, 146][j]))
    xs, ys = zip(*xy)
    scale = min(622 / (max(xs) - min(xs)), 345 / max(1, max(ys) - min(ys)))
    xy = [
        (430 + (x - (max(xs) + min(xs)) / 2) * scale, 488 + (y - (max(ys) + min(ys)) / 2) * scale) for x,
        y in xy
    ]
    legs = list(zip(xy, xy[1:]))
    for j, (a, b) in enumerate(legs):
        u = unit(diff(b, a))
        v = perp(u)
        m = half(a, b)
        if wh:
            duct(a, b, dirs[j], *wh, scale)
        elif kind and j == 1:
            valve(a, b, kind)
        else:
            L(a, b, 3.2)
            for p in [plus(a, u, 11), plus(b, u, -11)]:
                dot(p, 2.5)
                L(plus(p, v, -4), plus(p, v, 4), 0.88)
            if j == 0 or (j == n - 1 and (not kind)):
                arrow(plus(m, u, 7), u, 13, teal)
    if not wh:
        for i, p in enumerate(xy):
            if i in (0, n):
                drawflange(p, unit(diff(*legs[0 if i == 0 else -1])), 10)
            elif not kind or i not in (1, 2):
                a = plus(p, unit(diff(xy[i - 1], p)), 7)
                b = plus(p, unit(diff(xy[i + 1], p)), 7)
                L(a, p, 4.6, white)
                L(p, b, 4.6, white)
                c.setLineWidth(3.2)
                c.setStrokeColor(C(ink))
                c.bezier(*a, *p, *p, *b)
    keepout = [(90, 688)]
    extra = []
    for j, (a, b) in enumerate(legs):
        v = perp(unit(diff(b, a)))
        m = half(a, b)
        off = max(43, min(84, max(wh) * scale * 0.68 + 26)) if wh else 43

        def rank(o):
            mid = plus(m, v, o)
            aa = plus(a, v, o)
            bb = plus(b, v, o)
            clearance = min([norm(diff(mid, q)) * 0.75 for q in keepout] + [segdist(mid, h, t) for h, t in legs + extra] + [min((
                segdist(plus(aa, diff(bb, aa), g), p, q) for p,
                q in legs + extra
            )) for g in (0.17, 0.83)])
            border = min((min(x - 28, 821 - x, y - 235, 740 - y) for x, y in [aa, mid, bb]))
            return min(clearance, 60) + min(0, border - 8) * 5 - abs(o) * 0.18 + (12 if kind and j < 3 and (o < 0) else 0)
        o = max([off, -off, off + 22, -off - 22], key=rank)
        if kind and j in (0, 1, 2):
            o = -48
        # Manual dimension offsets where adjacent legs would obscure a label.
        selected = {
            15: [-55, 55, -55, -221, 39],
            16: [61, -48, 48, 229, -36],
            18: [62, -55, 30, 55, -55],
            19: [-54, 52, 32, 55, -55],
            35: [-65, 66, -62, -68, 60]
        }
        if nn in selected:
            o = selected[nn][j]
        dim(a, b, o, d['spec'][j][0], d['values'][j])
        keepout.append(plus(m, v, o))
        extra.append((plus(a, v, o), plus(b, v, o)))
    if kind:
        m = half(*legs[1])
        tag = plus(m, U, 53)
        badge(tag, d['tag'], 9, ink, pale, line)
        keepout.extend([tag, plus(m, U, 29)])
    if wh:
        badge(
            (167, 254),
            'SECTION    %s x %s    /    %s mm' % (wh[0], wh[1], d['values'][-1]),
            9.1,
            ink,
            pale,
            line
        )
    else:
        badge((167, 254), d['basis'][0][1] + '     /     ' + d['basis'][1][1], 9.2, ink, pale, line)
    for j, p in enumerate(xy):

        def score(q):
            x, y = q
            return min([segdist(q, a, b) for a, b in legs + extra] + [norm(diff(q, k)) - 14 for k in keepout] + [x - 30, 819 - x, y - 232, 738 - y]) - 0.16 * norm(diff(q, p))
        x, y = max(
            [plus(p, (cos(i * pi / 12), sin(i * pi / 12)), r) for r in ([47, 64, 76] if wh else [32, 48, 62]) for i in range(24)],
            key=score
        )
        q = (x, y)
        keepout.append(q)
        L(p, q, 0.68, grey)
        dot(q, 10, white, ink, 0.84)
        T(x, y - 2.8, 'P%d' % j, 8.1, 'Helvetica-Bold', ink, 0.5)
    finish(d)


def routes():
    """Define valve stations, pipe spools and rectangular ducts for the fictional CW-47 issue."""
    for i, (k, dn, od, wt, l0, ff, l1, l2, rise, h, edit) in enumerate(
        [
            ('Gate', 100, 114.3, 6.0, 1240, 300, 1060, 1560, 910, 470, {}),
            ('Globe', 80, 88.9, 5.5, 1150, 310, 980, 1400, 1150, 360, {2: 12}),
            ('Check', 150, 168.3, 7.1, 1470, 400, 1230, 1740, 960, 240, {1: 3}),
            ('Butterfly', 200, 219.1, 8.2, 1620, 180, 1300, 1610, 1320, 345, {5: -36, 6: 15}),
            ('Ball', 50, 60.3, 3.9, 950, 178, 940, 1200, 830, 190, {})
        ],
        1
    ):
        specs = [
            ('Inlet face to valve inlet', l0, 5),
            ('Valve face to face', ff, 2),
            ('Valve outlet to elbow CL', l1, 5),
            ('Offset between elbow CLs', l2, 5),
            ('Vertical leg to outlet face', rise, 5),
            ('Body / operator above CL', h, 5)
        ]
        d = schema(
            'Valve',
            i,
            k + ' valve station  /  ' + [
                'Filter isolation',
                'Bypass throttling',
                'Discharge non-return',
                'Return header',
                'Sample take-off'
            ][i - 1],
            ['GV', 'GLV', 'NRV', 'BFV', 'BV'][i - 1] + '-40' + str(i),
            'Water service    /    Line VW-4%02d' % i,
            specs,
            edit,
            [
                ('Straight pipe sections', 'DN%d' % dn, '3'),
                (k + ' valve, flanged', 'DN%d' % dn, '1'),
                ('Elbow, 90 deg', 'DN%d' % dn, '2'),
                ('Line flange', 'DN%d' % dn, '4'),
                ('Valve gasket and stud set', 'DN%d' % dn, '2')
            ],
            [
                ('PIPE SIZE', 'DN%d   OD %.1f' % (dn, od)),
                ('SPEC', 'CS-A1   WT %.1f' % wt),
                ('VALVE FACES', 'P1 and P2  /  flanged'),
                ('FLOW', 'P0 to P5'),
                ('CONNECTIONS', 'P0 and P5  /  tie-in faces')
            ],
            [
                'D01 and D03 include mating flange face offsets.',
                'D06 is a vertical envelope from the valve centreline.',
                'The inline symbol is schematic. See D02 for face spacing.'
            ],
            'VALVE STATION COORDINATES'
        )
        route(d, 'EEES' + ('U' if i % 2 else 'D'), i, kind=k)
    for i, (service, dirs, lens, dn, od, wt, ins, edit) in enumerate(
        [
            ('Filter inlet', 'ESUE', [2250, 1640, 1250, 1820], 100, 114.3, 6, 30, {}),
            ('Treated water return', 'SEDS', [1820, 2440, 1140, 1750], 80, 88.9, 5.5, 25, {2: -18}),
            ('Backwash discharge', 'EUSE', [2310, 1620, 1800, 2140], 150, 168.3, 7.1, 40, {3: 4}),
            ('Cooling loop supply', 'SDES', [1750, 1160, 1910, 2420], 65, 76.1, 5.2, 25, {1: 25, 5: 10}),
            ('Service water bypass', 'ESEUE', [2150, 1550, 1400, 1100, 1890], 50, 60.3, 3.9, 25, {}),
            ('Washdown header', 'SESDS', [1870, 1330, 1730, 980, 1950], 100, 114.3, 6, 30, {4: 6}),
            ('Drain collection', 'ESEDS', [2350, 1550, 1750, 1210, 1950], 125, 139.7, 6.3, 20, {}),
            ('Chilled water flow', 'SEUES', [2100, 1890, 1440, 1950, 1620], 200, 219.1, 8.2, 50, {6: -10}),
            (
                'Heat recovery return',
                'ESUES',
                [1720, 2130, 1230, 1860, 2090],
                80,
                88.9,
                5.5,
                40,
                {2: 5, 3: -5}
            ),
            (
                'Water transfer',
                'SEDESE',
                [2600, 2160, 1420, 1770, 1460, 2030],
                150,
                168.3,
                7.1,
                40,
                {3: -22, 6: 20}
            )
        ],
        1
    ):
        spec = [
            (
                'P%d to P%d   /   ' % (j, j + 1) + dict(E='east', S='south', U='rise', D='drop')[k],
                n,
                5
            ) for j,
            (k, n) in enumerate(zip(dirs, lens))
        ] + [('Insulation thickness', ins, 2)]
        size = 'DN%d' % dn
        specname = 'SS-B2' if i in (2, 4, 7, 9) else 'CS-A1'
        d = schema(
            'Pipe',
            i,
            service + '  /  Routed spool',
            'L-4%02d-%s' % (i, size),
            'Water services    /    Rack R-%02d' % i,
            spec,
            edit,
            [
                ('Pipe runs, centreline layout', size, len(lens)),
                ('Elbow, 90 deg', size, len(lens) - 1),
                ('Tie-in flange', size, 2),
                ('Insulation jacket', '%d mm' % (ins + edit.get(len(spec), 0)), '1 lot')
            ],
            [
                ('PIPE SIZE', 'DN%d   OD %.1f' % (dn, od)),
                ('SPEC', specname + '   WT %.1f' % wt),
                ('FLOW', 'P0 to P%d' % len(lens)),
                ('EXTREMITIES', 'Flanged tie-in faces'),
                ('JOINTS', 'Solid dots at weld positions')
            ],
            [
                'Set out to theoretical elbow intersections.',
                'Dotted weld locations are illustrative. No cut allowances.',
                'Insulation thickness is radial and external.'
            ],
            'SPOOL COORDINATES'
        )
        route(d, dirs, 10 + i)
    for i, (service, dirs, lens, width, height, lining, edit) in enumerate(
        [
            ('Supply air', 'ESUE', [2800, 2490, 1780, 2650], 600, 350, 25, {}),
            ('Extract air', 'SEDS', [3260, 2650, 1870, 2100], 500, 300, 20, {5: -50}),
            ('Return air', 'ESUSE', [2310, 2140, 1630, 2520, 2650], 550, 350, 25, {7: -10}),
            ('Fresh air intake', 'SEDE', [2400, 2970, 1700, 2630], 700, 450, 30, {3: -3}),
            ('Workshop exhaust', 'ESEUS', [2500, 2740, 2400, 1950, 2300], 450, 300, 20, {1: 28, 6: 25})
        ],
        1
    ):
        spec = [
            (
                'P%d to P%d   /   ' % (j, j + 1) + dict(E='east', S='south', U='rise', D='drop')[k],
                v,
                8
            ) for j,
            (k, v) in enumerate(zip(dirs, lens))
        ] + [('External section width', width, 3), ('External section height', height, 3), ('Internal lining, per face', lining, 2)]
        w = width + edit.get(len(lens) + 1, 0)
        h = height + edit.get(len(lens) + 2, 0)
        z = lining + edit.get(len(lens) + 3, 0)
        size = '%d x %d' % (w, h)
        d = schema(
            'HVAC',
            i,
            service + '  /  Rectangular duct',
            'AHU-04 / D-%02d' % i,
            'Air distribution    /    Zone M-%02d' % i,
            spec,
            edit,
            [
                ('Rectangular duct sections', size, len(dirs)),
                ('Square bend, 90 deg', size, len(dirs) - 1),
                ('Terminal frame', size, 2),
                ('Acoustic lining', str(z) + ' mm', '1 lot')
            ],
            [
                ('SECTION', size + ' external'),
                ('DUCT CLASS', 'GALV-D1 / 0.9 mm sheet'),
                ('LINING', str(z) + ' mm internal'),
                ('AIRFLOW', 'P0 to P%d' % len(lens)),
                ('END FRAMES', 'P0 and P%d' % len(lens))
            ],
            [
                'Lengths run to the centreline intersection at each bend.',
                'W x H describes the horizontal section before lining.',
                'Risers retain the same section. Frames drawn symbolically.'
            ],
            'DUCT CENTRELINE COORDINATES'
        )
        route(d, dirs, 30 + i, (w, h))


def writecsv(f, h, rows):
    with f.open('w', encoding='utf-8', newline='') as stream:
        w = csv.writer(stream, lineterminator='\n')
        w.writerow(h)
        w.writerows(rows)


def envelope(points):

    def outline(points):
        q = []
        for p in points:
            while len(q) > 1 and (q[-1][0] - q[-2][0]) * (p[1] - q[-2][1]) - (q[-1][1] - q[-2][1]) * (p[0] - q[-2][0]) <= 0:
                q.pop()
            q.append(p)
        return q[:-1]
    s = sorted(set(points))
    return outline(s) + outline(s[::-1])


def cyl(x, y, z, length, r, axis=0, bg='#dfedf2', edge=ink):

    def ring(d):
        pts = []
        for i in range(64):
            a = i * pi / 32
            u = r * cos(a)
            v = r * sin(a)
            pts.append(Q(*plus((x, y, z), [(d, u, v), (u, d, v), (u, v, d)][axis])))
        return pts
    a, b = (ring(0), ring(length))
    poly(envelope(a + b), bg, edge, 1.04)
    poly(b, pale, edge, 0.87)


def block(x, y, z, l, w, h):
    a = [Q(x + i * l, y + j * w, z) for i, j in [(0, 0), (0, 1), (1, 1), (1, 0)]]
    b = [Q(x + i * l, y + j * w, z + h) for i, j in [(0, 0), (0, 1), (1, 1), (1, 0)]]
    for i in (1, 2):
        poly([a[i], a[i + 1], b[i + 1], b[i]], ['', '#cedee3', '#e1edf2'][i])
    poly(b, '#f5fafb')


def lead(p, t, s):
    q = (t[0] + (-38 if t[0] > p[0] else 38), t[1])
    L(p, q, 0.85, grey)
    L(q, t, 0.85, grey)
    dot(p, 1.6, teal, teal)
    badge(t, s, 8.9, ink, pale, line)


def equipment():
    """Draw separator and pump envelopes in their respective local coordinate systems."""
    global Q
    d = schema(
        'Separator',
        1,
        'Horizontal separator  /  Nozzle orientation and supports',
        'V-401',
        'Air and water separation',
        [
            ('Shell tangent length', 4000, 8),
            ('Outside diameter', 1400, 4),
            ('Axis above support plane', 1300, 5),
            ('Saddle centre spacing', 2800, 5),
            ('N1 east of west tangent', 650, 4),
            ('N2 east of west tangent', 3100, 4),
            ('Top nozzle face elevation', 2300, 5),
            ('End head projection, each', 350, 3),
            ('N3 axial projection beyond head', 250, 4)
        ],
        {6: 18},
        [
            ('Horizontal cylindrical shell', 'OD 1400', 1),
            ('Dished head', 'H 350', 2),
            ('Sliding / fixed saddle', 'Pair', 1),
            ('N1 inlet neck and flange', 'DN150', 1),
            ('N2 vent neck and flange', 'DN80', 1),
            ('N3 liquid outlet and flange', 'DN100', 1)
        ],
        [
            ('SHELL', 'CS shell / wall 10 mm'),
            ('ORIGIN', 'West tangent at centreline in plan'),
            ('ELEVATION', 'Support plane = 0 locally'),
            ('SUPPORTS', 'Saddles symmetric about mid-length'),
            ('AZIMUTH', 'N1 and N2 top / N3 east')
        ],
        [
            'Locate N1 and N2 from the west shell tangent.',
            'Both heads project equally beyond the shell tangents.',
            'Saddle coordinates refer to base centres.'
        ],
        'LOCAL NOZZLE FACES AND SADDLE BASES'
    )
    start(d)
    l, od, h, b, n1, n2, top, head, proj3 = d['values']
    r = od / 2
    s1 = (l - b) / 2
    s2 = l - s1
    end = l + head + proj3
    Q = lambda x, y, z: plus((242, 472), proj((x, y, z)), 0.099)
    setting([
        ('WEST TL', (0, 0, h)),
        ('N1 / IN', (n1, 0, top)),
        ('N2 / VENT', (n2, 0, top)),
        ('N3 / OUT', (end, 0, h)),
        ('S1', (s1, 0, 0)),
        ('S2', (s2, 0, 0))
    ])
    for s in (s1, s2):
        block(s - 145, -550, 0, 290, 1100, 75)
        block(s - 75, -455, 75, 150, 910, 780)

    def dish(x, sign):
        pts = []
        for k in range(21):
            a = k * pi / 40
            for j in range(64):
                t = j * pi / 32
                pts.append(Q(x + sign * head * sin(a), r * cos(a) * cos(t), h + r * cos(a) * sin(t)))
        poly(envelope(pts), pale, ink, 1.2)
    dish(0, -1)
    cyl(0, 0, h, l, r)
    dish(l, 1)

    def seam(x):
        poly([Q(x, r * cos(j * pi / 32), h + r * sin(j * pi / 32)) for j in range(64)], None, grey, 0.75)
    for x in (0, l):
        seam(x)
    for x in (s1, s2):
        for dx in (-75, 75):
            p = [Q(x + dx, r * cos(t * pi / 32), h + r * sin(t * pi / 32)) for t in range(-8, 25)]
            for a, bb in zip(p, p[1:]):
                L(a, bb, 0.7, teal)
    for x, a in [(n1, 82), (n2, 46)]:
        cyl(x, 0, h + r - 35, top - h - r + 15, a, 2)
        cyl(x, 0, top - 34, 34, a + 64, 2, cyan)
        cyl(x, 0, top, 0, a - 8, 2)
        L(Q(x, 0, top + 60), Q(x, 0, h), 0.62, teal, [6, 3, 1, 3])
    cyl(l + head - 22, 0, h, proj3, 58)
    cyl(end - 28, 0, h, 28, 110, 0, cyan)
    cyl(end, 0, h, 0, 48)
    L(Q(-head - 100, 0, h), Q(end + 160, 0, h), 0.66, teal, [6, 3, 1, 3])
    dim(Q(0, 0, h + r), Q(l, 0, h + r), 100, 'D01', l)
    dim(Q(0, 0, h - r), Q(0, 0, h + r), 95, 'D02', od)
    dim(Q(l, 0, 0), Q(l, 0, h), -125, 'D03', h)
    dim(Q(s1, 0, 0), Q(s2, 0, 0), -62, 'D04', b)
    lead(Q(n1, 0, top), (176, 728), 'N1    DN150')
    lead(Q(n2, 0, top), (654, 625), 'N2    DN80')
    lead(Q(end, 0, h), (740, 487), 'N3    DN100')
    lead(Q(s1, 410, 140), (124, 426), 'S1    FIXED')
    lead(Q(s2, 410, 140), (352, 285), 'S2    SLIDING')
    badge((151, 253), 'WEST TL    /    TANGENT LINE', 9, ink, pale, line)
    finish(d)
    d = schema(
        'Pump',
        1,
        'End-suction pump  /  Skid and connection layout',
        'P-401A',
        'Recovered water transfer',
        [
            ('Skid length', 2200, 5),
            ('Skid width', 850, 5),
            ('Skid top elevation', 145, 3),
            ('Suction axis elevation', 525, 4),
            ('Discharge face elevation', 890, 5),
            ('Discharge east of datum', 1640, 5),
            ('Suction face east of datum', 2370, 5),
            ('Longitudinal anchor pitch', 2000, 3),
            ('Transverse anchor pitch', 690, 3)
        ],
        {},
        [
            ('Fabricated steel base', '2200 x 850', 1),
            ('Motor, foot mounted', 'Frame M18', 1),
            ('Coupling and guard', 'Type G2', 1),
            ('Bearing housing', 'Type B4', 1),
            ('End-suction pump casing', 'Type EP2', 1),
            ('N1 suction flange', 'DN150', 1),
            ('N2 discharge flange', 'DN100', 1),
            ('Anchor holes', 'Dia 24', 4)
        ],
        [
            ('DATUM', 'West end of skid at mid-width'),
            ('ELEVATION', 'Skid underside = 0 locally'),
            ('AXIS', 'Motor and pump on centreline'),
            ('ANCHORS', 'Symmetric about skid centre'),
            ('FACES', 'N1 east / N2 vertical up')
        ],
        [
            'Coordinates give flange centres and anchor centres.',
            'Anchor holes are dimensioned by pitch, centred as a set.',
            'Guard and driver details show envelopes only.'
        ],
        'LOCAL CONNECTIONS AND ANCHOR HOLES'
    )
    start(d)
    l, w, t, h, top, dx, sx, ax, ay = d['values']
    x1 = (l - ax) / 2
    x2 = l - x1
    y = ay / 2
    Q = lambda x, y, z: plus((279, 566), proj((x, y, z)), 0.192)
    setting([
        ('N1 / SUCTION', (sx, 0, h)),
        ('N2 / DELIVERY', (dx, 0, top)),
        ('A1', (x1, y, 0)),
        ('A2', (x2, y, 0)),
        ('A3', (x1, -y, 0)),
        ('A4', (x2, -y, 0))
    ])
    block(0, -w / 2, 0, l, w, t)
    for x in (x1, x2):
        for a in (y, -y):
            cyl(x, a, t, 0, 12)
    for x in (160, 620, 1150, 1580, 1820):
        block(x, -240, t, 110, 480, h - t - 100)
    cyl(55, 0, h, 770, 258)
    for x in [
        80, 155, 185, 215, 245, 275, 305, 335, 365, 395, 425, 455, 485, 515, 545, 575, 605, 635, 665, 695, 725, 755, 790
    ]:
        cyl(x, 0, h, 9, 267, 0, pale, grey)
    block(390, -100, h + 233, 180, 200, 105)
    cyl(813, 0, h, 300, 143, 0, cyan)
    cyl(1110, 0, h, 349, 114)
    cyl(1425, 0, h, 434, 306)
    cyl(1800, 0, h, 48, 312, 0, cyan)
    cyl(dx, 0, h + 210, top - h - 230, 56, 2)
    cyl(dx, 0, top - 26, 26, 116, 2, cyan)
    cyl(dx, 0, top, 0, 52, 2)
    cyl(1846, 0, h, sx - 1856, 90)
    cyl(sx - 32, 0, h, 32, 142, 0, cyan)
    cyl(sx, 0, h, 0, 72)
    L(Q(-180, 0, h), Q(sx + 195, 0, h), 0.67, teal, [7, 3, 1, 3])
    dim(Q(0, w / 2, 0), Q(l, w / 2, 0), -57, 'D01', l)
    dim(Q(l, -w / 2, 0), Q(l, w / 2, 0), 65, 'D02', w)
    dim(Q(sx, 0, 0), Q(sx, 0, h), -86, 'D04', h)
    dim(Q(0, 0, top), Q(dx, 0, top), 20, 'D06', dx)
    lead(Q(dx, 0, top), (663, 670), 'N2    DN100')
    lead(Q(sx, 0, h), (742, 545), 'N1    DN150')
    lead(Q(445, 240, h), (122, 581), 'MOTOR')
    lead(Q(977, 80, h + 102), (568, 630), 'GUARD')
    badge((171, 255), '4 x DIA 24    /    ANCHORS A1 TO A4', 9, ink, pale, line)
    finish(d)

if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python tools/generate.py FRESH_DIRECTORY')
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=False)
    (out / 'drawings').mkdir()
    ref = out / 'reference'
    ref.mkdir()
    baseline = []
    expected = []
    index = []
    routes()
    equipment()
    writecsv(
        ref / 'B01.csv',
        ['drawing', 'family', 'key', 'characteristic', 'unit', 'target_mm', 'minus_mm', 'plus_mm'],
        baseline
    )
    writecsv(ref / 'expected.csv', ['drawing', 'key', 'printed_mm', 'expected'], expected)
    writecsv(ref / 'index.csv', ['drawing', 'family', 'title', 'tag', 'service'], index)
    print('Created', len(index), 'sheets and', len(baseline), 'checks.')
