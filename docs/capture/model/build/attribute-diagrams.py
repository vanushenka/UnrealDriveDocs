"""Writes the five diagrams of the attribute pages as plain SVG under docs/source/img/attributes/:

    python attribute-diagrams.py [exponent] [curb-cut] [lofting] [lifecycle] [segment]

The shapes are plotted from the attributes' own rules, written out below in a line each:
- Cross Section: the surface drops by Depth * (1 - d / Falloff Width) ^ Exponent at a distance d in from the edge, flat
  beyond Falloff Width.
- Curb Cut: at a share p of the way from the curb to the cut's far side (p = 0 at the curb, 1 at Alpha of the lane's width)
  the flat bottom is lerp(Width A, Width B, p) long and each ramp lerp(Falloff A, Falloff B, p), both centred on the key.
- Lofting (Relative): X = -1 is the lane's left edge, X = 1 its right edge, Y is in half lane widths, swept along S.
- One segment: a cubic Hermite curve from StartPos to EndPos with StartTangent and EndTangent; the lane's edges at
  Left Width and Right Width from it, across its direction.
Style: docs/IMAGES.md "Diagrams and model figures" -- 980 px canvas on white, the UI font stack, title 15 px semibold,
text 12.5 px, ink #1f2733 / #5b6470, 8 px corners, 1.4 px lines, the group tints, leaders 1.1 px ending in a dot.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'source', 'img', 'attributes'))

W = 980
PAD = 24
FONT = 'Segoe UI, system-ui, sans-serif'
INK = '#1f2733'
INK2 = '#5b6470'
WHITE = '#ffffff'
ACCENT = '#1b6ca8'
LANE = '#7fb2e8'
SIDEWALK = '#8cc79a'
TINT = {'roads': '#e3eefc', 'junctions': '#e4f6e8', 'details': '#f3edfb', 'derived': '#fff6e0'}
LINE = 1.4
LEAD = 1.1
CURVE = 2.2
CORNER = 8
DOT = 2.6
TITLE = 15
TEXT = 12.5
TITLE_TO_TEXT = 19
TEXT_LINE = 16
TITLE_MID = 4.8          # the middle of a title's lower-case letters above its baseline, where a leader ends
LEADER_TO_TEXT = 6
HEAD_LONG = 9.0
HEAD_WIDE = 8.0
TICK = 10.0              # the ticks at a dimension line's ends
GUIDE_DASH = '4 3'


def n(v):
    t = ('%.2f' % v).rstrip('0').rstrip('.')
    return '0' if t in ('-0', '') else t


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def pts(points):
    return ' L'.join('%s,%s' % (n(x), n(y)) for x, y in points)


def lerp(a, b, t):
    return a + (b - a) * t


class Svg:
    def __init__(self, height, label):
        self.h = height
        self.label = label
        self.out = []

    def add(self, s):
        self.out.append(s)

    def box(self, x, y, w, h, fill, stroke=INK):
        self.add('<rect x="%s" y="%s" width="%s" height="%s" rx="%d" fill="%s" stroke="%s" stroke-width="%s"/>'
                 % (n(x), n(y), n(w), n(h), CORNER, fill, stroke, n(LINE)))

    def poly(self, points, fill, stroke=None, width=LINE):
        line = '' if stroke is None else ' stroke="%s" stroke-width="%s" stroke-linejoin="round"' % (stroke, n(width))
        self.add('<path d="M%s Z" fill="%s"%s/>' % (pts(points), fill, line))

    def line(self, points, colour=INK, width=LINE, extra=''):
        self.add('<path d="M%s" fill="none" stroke="%s" stroke-width="%s"%s/>' % (pts(points), colour, n(width), extra))

    def guide(self, points):
        self.line(points, INK2, LEAD, ' stroke-dasharray="%s"' % GUIDE_DASH)

    def title(self, x, y, text, anchor='start'):
        self.add('<text x="%s" y="%s" class="h"%s>%s</text>' % (n(x), n(y), anchor_of(anchor), esc(text)))

    def text(self, x, y, lines, anchor='start', cls='s'):
        for i, line in enumerate(lines):
            self.add('<text x="%s" y="%s" class="%s"%s>%s</text>'
                     % (n(x), n(y + i * TEXT_LINE), cls, anchor_of(anchor), esc(line)))

    def block(self, x, y, title, lines, anchor='start'):
        """A title and its text lines; y is the title's baseline."""
        self.title(x, y, title, anchor)
        self.text(x, y + TITLE_TO_TEXT, lines, anchor)

    def head(self, tip, direction, colour=INK, long=HEAD_LONG, wide=HEAD_WIDE):
        ux, uy = direction
        base = (tip[0] - ux * long, tip[1] - uy * long)
        self.poly([tip, (base[0] - uy * wide / 2, base[1] + ux * wide / 2), (base[0] + uy * wide / 2, base[1] - ux * wide / 2)],
                  colour)

    def arrow(self, points, colour=INK, width=LINE, long=HEAD_LONG, wide=HEAD_WIDE):
        (x0, y0), (x1, y1) = points[-2], points[-1]
        u = unit(x1 - x0, y1 - y0)
        self.line(points[:-1] + [(x1 - u[0] * long * 0.6, y1 - u[1] * long * 0.6)], colour, width)
        self.head((x1, y1), u, colour, long, wide)

    def dimension(self, a, b):
        """A dimension line from a to b with a tick across each end."""
        u = unit(b[0] - a[0], b[1] - a[1])
        v = (-u[1] * TICK / 2, u[0] * TICK / 2)
        self.line([a, b], INK, LEAD)
        for p in (a, b):
            self.line([(p[0] - v[0], p[1] - v[1]), (p[0] + v[0], p[1] + v[1])], INK, LEAD)

    def callout(self, dot, x, baseline, title, lines=(), anchor='start', elbow=None):
        """A label whose leader runs from the dot on the thing -- through an elbow level with the title, where given -- to
        the title's middle; x and the anchor place the text, the baseline is the title's."""
        mid = baseline - TITLE_MID
        end = x - LEADER_TO_TEXT if anchor == 'start' else x + LEADER_TO_TEXT
        way = [dot] + ([(elbow, mid)] if elbow is not None else []) + [(end, mid)]
        self.add('<path d="M%s" class="lead"/>' % pts(way))
        self.add('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (n(dot[0]), n(dot[1]), n(DOT), INK))
        self.block(x, baseline, title, list(lines), anchor)

    def ring(self, at, r=5.0):
        self.add('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="1.6"/>' % (n(at[0]), n(at[1]), n(r), WHITE, INK))

    def write(self, name):
        style = ('.h{fill:%s;font-weight:600;font-size:%dpx}.s{fill:%s;font-size:%spx}.k{fill:%s;font-size:%spx}'
                 '.lead{stroke:%s;stroke-width:%s;fill:none}' % (INK, TITLE, INK2, n(TEXT), INK, n(TEXT), INK, n(LEAD)))
        head = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="%s" '
                'role="img" aria-label="%s">' % (W, self.h, W, self.h, FONT, esc(self.label)),
                '<defs><style>%s</style></defs>' % style,
                '<rect width="100%%" height="100%%" fill="%s"/>' % WHITE]
        path = os.path.join(OUT, name)
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(head + self.out + ['</svg>']) + '\n')
        print('wrote', path)


def anchor_of(anchor):
    return '' if anchor == 'start' else ' text-anchor="%s"' % anchor


def unit(dx, dy):
    d = math.hypot(dx, dy)
    return (dx / d, dy / d) if d else (0.0, 0.0)


# -- cross-section-attribute-exponent --------------------------------------------------------------------------------------

EXP_DEPTH_CM = 30.0          # the defaults of Depth and Falloff Width
EXP_FALLOFF_CM = 150.0
EXP_CM_PX = 3.2              # one scale both ways: the profile is drawn true
EXP_CURB_CM = 15.0           # the curb's height above the flat surface, for the picture only
EXP_SAMPLES = 120


def drop_cm(d_cm, exponent):
    """Cross Section: how far the surface drops at d cm in from the edge."""
    t = 1.0 - min(max(d_cm / EXP_FALLOFF_CM, 0.0), 1.0)
    return EXP_DEPTH_CM * t ** exponent


def exponent():
    edge_x, y0 = 690.0, 136.0
    inner_x = edge_x - EXP_FALLOFF_CM * EXP_CM_PX
    bottom = y0 + EXP_DEPTH_CM * EXP_CM_PX
    curb_w = 64.0
    curb_top = y0 - EXP_CURB_CM * EXP_CM_PX
    svg = Svg(332, 'Three edge profiles with one Depth and Falloff Width, drawn at Exponent 2, 1 and 0.5: each drops from '
                   'the flat surface to Depth at the curb')

    def at(d_cm, e):
        return edge_x - d_cm * EXP_CM_PX, y0 + drop_cm(d_cm, e) * EXP_CM_PX

    # the curb, and the guides of the two dimensions
    svg.poly([(edge_x, curb_top), (edge_x + curb_w, curb_top), (edge_x + curb_w, bottom), (edge_x, bottom)], SIDEWALK)
    depth_x = edge_x + curb_w + 26
    svg.guide([(inner_x, y0), (depth_x + 6, y0)])
    svg.guide([(edge_x + curb_w, bottom), (depth_x + 6, bottom)])
    falloff_y = bottom + 34
    svg.guide([(inner_x, y0 + 8), (inner_x, falloff_y + 6)])
    svg.guide([(edge_x, bottom + 6), (edge_x, falloff_y + 6)])
    # the flat surface, then the three falloffs
    svg.line([(PAD + 16, y0), (inner_x, y0)], ACCENT, CURVE, ' stroke-linecap="round"')
    styles = {2.0: '', 1.0: ' stroke-dasharray="9 5"', 0.5: ' stroke-dasharray="2 4" stroke-linecap="round"'}
    for e, dash in styles.items():
        curve = [at(EXP_FALLOFF_CM * (1 - i / EXP_SAMPLES), e) for i in range(EXP_SAMPLES + 1)]
        svg.line(curve, ACCENT, CURVE, dash + ' stroke-linejoin="round"')
    # the dimensions
    svg.dimension((depth_x, y0), (depth_x, bottom))
    svg.block(depth_x + 14, (y0 + bottom) / 2 - 4, 'Depth', ['30 cm'])
    svg.dimension((inner_x, falloff_y), (edge_x, falloff_y))
    svg.block((inner_x + edge_x) / 2, falloff_y + 24, 'Falloff Width', ['150 cm'], 'middle')
    # the labels
    title_y = 44
    d1 = at(EXP_FALLOFF_CM * 0.62, 1.0)
    svg.callout(d1, d1[0] + 26, title_y, 'Exponent 1', ['a straight slope'])
    d2 = at(EXP_FALLOFF_CM * 0.4, 2.0)
    svg.callout(d2, d2[0] + 26, title_y, 'Exponent 2', ['gentle inside, steep at the curb'])
    d5 = at(EXP_FALLOFF_CM * 0.93, 0.5)
    svg.callout(d5, inner_x - 40, y0 + 62, 'Exponent 0.5', ['the reverse'], 'end', inner_x - 34)
    dc = (edge_x + curb_w * 0.6, curb_top)
    svg.callout(dc, dc[0] + 26, title_y, 'Curb', ['the edge of the', 'driving surface'])
    svg.write('cross-section-attribute-exponent.svg')


# -- curb-cut-attribute-shape ----------------------------------------------------------------------------------------------

CUT_CM_PX = 1.0
CUT_WIDTH_A_CM = 200.0       # Width A and Falloff A at their defaults; the B pair set to show a wedge with its own ramps
CUT_FALLOFF_A_CM = 50.0
CUT_WIDTH_B_CM = 100.0
CUT_FALLOFF_B_CM = 40.0
CUT_ALPHA = 0.5
CUT_LANE_CM = 200.0          # the sidewalk lane's width
CUT_ROAD_CM = 70.0           # as much of the road as shows below the curb
CUT_BOTTOM = '#b9c2cc'       # the flat bottom, at road level
CUT_RAMP = '#dde2e8'         # the ramps


def cut_half_widths(p):
    """Curb Cut at a share p of the way in: (half the flat bottom, half the bottom and one ramp), in cm."""
    width = lerp(CUT_WIDTH_A_CM, CUT_WIDTH_B_CM, p)
    falloff = lerp(CUT_FALLOFF_A_CM, CUT_FALLOFF_B_CM, p)
    return width / 2, width / 2 + falloff


def curb_cut():
    cx = 500.0
    lane_top = 88.0
    curb_y = lane_top + CUT_LANE_CM * CUT_CM_PX
    far_y = curb_y - CUT_ALPHA * CUT_LANE_CM * CUT_CM_PX
    road_bottom = curb_y + CUT_ROAD_CM * CUT_CM_PX
    left, right = PAD + 16, W - PAD - 16
    svg = Svg(road_bottom + 92, 'A curb cut seen from above: a flat bottom of Width A with a ramp of Falloff A on each side '
                                'at the curb, narrowing to Width B and Falloff B at the far side, Alpha across the lane')
    svg.poly([(left, lane_top), (right, lane_top), (right, curb_y), (left, curb_y)], SIDEWALK)
    svg.poly([(left, curb_y), (right, curb_y), (right, road_bottom), (left, road_bottom)], LANE)
    (ib, ob), (if_, of) = cut_half_widths(0.0), cut_half_widths(1.0)
    s = CUT_CM_PX
    svg.poly([(cx - ob * s, curb_y), (cx + ob * s, curb_y), (cx + of * s, far_y), (cx - of * s, far_y)], CUT_RAMP, INK, LINE)
    svg.poly([(cx - ib * s, curb_y), (cx + ib * s, curb_y), (cx + if_ * s, far_y), (cx - if_ * s, far_y)], CUT_BOTTOM, INK, LINE)
    svg.line([(left, curb_y), (right, curb_y)], INK, 2.2)
    # the A pair just below the curb, the B pair just above the far side
    a_y, b_y = curb_y + 18, far_y - 18
    svg.line([(cx - ob * s, a_y), (cx + ob * s, a_y)], INK, LEAD)
    for x in (-ob, -ib, ib, ob):
        svg.line([(cx + x * s, a_y - TICK / 2), (cx + x * s, a_y + TICK / 2)], INK, LEAD)
    svg.line([(cx - of * s, b_y), (cx + of * s, b_y)], INK, LEAD)
    for x in (-of, -if_, if_, of):
        svg.line([(cx + x * s, b_y - TICK / 2), (cx + x * s, b_y + TICK / 2)], INK, LEAD)
    # Alpha: from the curb to the far side, beside the cut
    alpha_x = cx + ob * s + 40
    svg.guide([(cx + of * s + 4, far_y), (alpha_x + 6, far_y)])
    svg.dimension((alpha_x, curb_y), (alpha_x, far_y))
    svg.block(alpha_x + 14, (curb_y + far_y) / 2 - 4, 'Alpha', ['0.5: half the lane\'s width'])
    # the labels
    top_y = 40
    bottom_y = road_bottom + 38
    svg.callout((cx - 20, b_y), cx - 160, top_y, 'Width B', ['the flat bottom at the far side'], 'end', None)
    svg.callout((cx + (if_ + of) / 2 * s, b_y), cx + 120, top_y, 'Falloff B', ['each ramp there'])
    svg.callout((cx - 20, a_y), cx - 160, bottom_y, 'Width A', ['the flat bottom at the curb;', 'the key is in its middle'],
                'end')
    svg.callout((cx + (ib + ob) / 2 * s, a_y), cx + 150, bottom_y, 'Falloff A', ['each ramp at the curb'])
    svg.callout((right - 140, curb_y), right - 114, bottom_y, 'Curb', ['where the sidewalk', 'meets the road'])
    svg.write('curb-cut-attribute-shape.svg')


# -- lofting-cross-section -------------------------------------------------------------------------------------------------

# The cross-section in the Relative coordinates: X from -1 (the lane's left edge) to 1 (its right edge), Y in half lane
# widths. A deck under the lane and a parapet at each edge, each a closed curve (a box here).
LOFT_DECK = (-1.0, 1.0, -0.36, 0.0)          # x0, x1, y0, y1
LOFT_PARAPETS = ((-1.0, -0.84, 0.0, 0.44), (0.84, 1.0, 0.0, 0.44))
LOFT_PANEL_PX = 100.0        # px a unit in the 2D panel
LOFT_VIEW_PX = 62.0          # px a unit across (R, H) in the swept view
LOFT_DEPTH = (0.62, 0.36)    # the swept view's S axis: px right and up a px of R
LOFT_LENGTH = 7.0            # the lane's length shown, in units
LOFT_FRONT = '#e3eefc'
LOFT_SIDE = '#c6daf2'
LOFT_TOP = '#eef4fd'


def lofting():
    svg = Svg(356, 'A cross-section drawn in R and H from -1 to 1, swept along the lane in S into one continuous mesh: a deck '
                   'under the lane and a parapet at each edge')
    # the 2D panel
    ox, oy, u = 168.0, 212.0, LOFT_PANEL_PX
    svg.add('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="%s" stroke-width="%s" stroke-dasharray="%s"/>'
            % (n(ox - u), n(oy - u), n(2 * u), n(2 * u), INK2, n(LEAD), GUIDE_DASH))
    svg.arrow([(ox - u - 18, oy), (ox + u + 30, oy)], INK2, 1.2)
    svg.arrow([(ox, oy + u + 14), (ox, oy - u - 26)], INK2, 1.2)
    svg.title(ox + u + 36, oy + 5, 'R')
    svg.title(ox + 14, oy - u - 14, 'H')
    for v, label in ((-1, '−1'), (1, '1')):
        svg.text(ox + v * u, oy + u + 18, [label], 'middle', 'k')
    svg.text(ox - u - 8, oy - u + 4, ['1'], 'end', 'k')

    def panel(x, y):
        return ox + x * u, oy - y * u
    for x0, x1, y0, y1 in (LOFT_DECK,) + LOFT_PARAPETS:
        svg.poly([panel(x0, y0), panel(x1, y0), panel(x1, y1), panel(x0, y1)], LOFT_FRONT, ACCENT, CURVE)
    svg.block(ox - u, 34, 'Cross-section', ['X from the lane\'s left edge (−1) to its right', 'edge (1), Y in half lane widths'])

    # the swept view: R across, H up, S into the page up to the right
    vx, vy, k = 512.0, 262.0, LOFT_VIEW_PX

    def view(r, h, s):
        return vx + r * k + s * k * LOFT_DEPTH[0], vy - h * k - s * k * LOFT_DEPTH[1]

    def swept_box(x0, x1, y0, y1, top_fill):
        far = LOFT_LENGTH
        svg.poly([view(x1, y0, 0), view(x1, y0, far), view(x1, y1, far), view(x1, y1, 0)], LOFT_SIDE, ACCENT, LINE)
        svg.poly([view(x0, y1, 0), view(x1, y1, 0), view(x1, y1, far), view(x0, y1, far)], top_fill, ACCENT, LINE)
        svg.poly([view(x0, y0, 0), view(x1, y0, 0), view(x1, y1, 0), view(x0, y1, 0)], LOFT_FRONT, ACCENT, CURVE)
    swept_box(*LOFT_DECK, LANE)
    for p in LOFT_PARAPETS:
        swept_box(*p, LOFT_TOP)
    # S, along the lane above its left parapet
    top_left = LOFT_PARAPETS[0][3]
    s0, s1 = view(-1.0, top_left, 0.6), view(-1.0, top_left, 4.4)
    along = unit(s1[0] - s0[0], s1[1] - s0[1])
    off = (along[1] * 18, -along[0] * 18)
    svg.arrow([(s0[0] + off[0], s0[1] + off[1]), (s1[0] + off[0], s1[1] + off[1])], INK2, 1.2)
    svg.title(s1[0] + off[0] - 6, s1[1] + off[1] - 10, 'S', 'end')
    # from the panel to the view
    svg.arrow([(ox + u + 64, oy - 20), (vx - k - 20, oy - 20)], INK, LINE)
    svg.text((ox + u + 64 + vx - k - 20) / 2, oy - 30, ['swept along the lane'], 'middle')
    # the labels
    lane_dot = view(0.1, 0.0, LOFT_LENGTH * 0.55)
    svg.callout(lane_dot, lane_dot[0] + 150, 44, 'Lane', ['the deck\'s top lies on it'])
    mesh_dot = view(1.0, -0.2, LOFT_LENGTH * 0.42)
    svg.callout(mesh_dot, mesh_dot[0] + 60, 326, 'Lofted mesh', ['one piece, no joints'])
    svg.write('lofting-cross-section.svg')


# -- generate-blueprint-lifecycle ------------------------------------------------------------------------------------------

def lifecycle():
    svg = Svg(372, 'BeginGenerateAsset fires once, GenerateAsset once per segment, EndGenerateAsset once; all three reach '
                   'one shared component on the target actor through Get Or Add Generated Component')
    bw, bh, gap, stack = 262.0, 74.0, 52.0, 6.0
    x0 = (W - 3 * bw - 2 * gap) / 2
    top = PAD + 2 * stack
    events = [('BeginGenerateAsset', 'once, before the first segment'), ('GenerateAsset', 'once per segment'),
              ('EndGenerateAsset', 'once, after the last segment')]
    centres = []
    for i, (title, line) in enumerate(events):
        x = x0 + i * (bw + gap)
        if i == 1:
            for j in (2, 1):
                svg.box(x + j * stack, top - j * stack, bw, bh, TINT['roads'])
        svg.box(x, top, bw, bh, TINT['roads'])
        svg.block(x + 16, top + 30, title, [line])
        centres.append(x + bw / 2)
        if i:
            behind = 2 * stack if i == 2 else 0.0      # the stack of GenerateAsset stands out to its right
            svg.arrow([(x - gap + behind + 6, top + bh / 2), (x - 6, top + bh / 2)])
    pill_w, pill_h = 300.0, 32.0
    pill_x, pill_y = W / 2 - pill_w / 2, top + bh + 54
    for c in centres:
        target = (W / 2 + (c - W / 2) * 0.32, pill_y)
        svg.arrow([(c, top + bh + 4), target])
    svg.box(pill_x, pill_y, pill_w, pill_h, WHITE, INK2)
    svg.text(W / 2, pill_y + 21, ['Get Or Add Generated Component'], 'middle', 'k')
    actor_y = pill_y + pill_h + 40
    actor_h = 372 - PAD - actor_y
    svg.box(x0, actor_y, 3 * bw + 2 * gap, actor_h, WHITE)
    svg.block(x0 + 16, actor_y + 30, 'Target Actor', ['the actor to build on'])
    comp_w = 300.0
    comp_y = actor_y + 18
    svg.box(W / 2 - comp_w / 2, comp_y, comp_w, actor_h - 36, TINT['derived'])
    svg.block(W / 2 - comp_w / 2 + 16, comp_y + 30, 'Shared component', ['made on the first call, found on every later one'])
    svg.arrow([(W / 2, pill_y + pill_h + 4), (W / 2, comp_y - 2)])
    svg.write('generate-blueprint-lifecycle.svg')


# -- generate-blueprint-segment --------------------------------------------------------------------------------------------

SEG_PX_M = 38.0              # px a metre
SEG_END_M = (15.0, 1.2)      # EndPos from StartPos, metres: along, to the left
SEG_START_TANGENT_M = (16.0, 2.4)
SEG_END_TANGENT_M = (16.0, -0.8)
SEG_LEFT_M = 2.45            # Left Width and Right Width: a run at Alpha 0.7 of a 3.5 m lane
SEG_RIGHT_M = 1.05
SEG_SAMPLES = 60
SEG_TANGENT_PX = 84.0        # a tangent's arrow
SEG_AXIS_PX = 40.0           # the transform's axes at Alpha 0.5


def hermite(t):
    """One segment: the point and the direction at t of the cubic Hermite curve, metres."""
    p1, t0, t1 = SEG_END_M, SEG_START_TANGENT_M, SEG_END_TANGENT_M
    h01, h10, h11 = -2 * t ** 3 + 3 * t ** 2, t ** 3 - 2 * t ** 2 + t, t ** 3 - t ** 2
    d01, d10, d11 = -6 * t ** 2 + 6 * t, 3 * t ** 2 - 4 * t + 1, 3 * t ** 2 - 2 * t
    point = (h10 * t0[0] + h01 * p1[0] + h11 * t1[0], h10 * t0[1] + h01 * p1[1] + h11 * t1[1])
    return point, unit(d10 * t0[0] + d01 * p1[0] + d11 * t1[0], d10 * t0[1] + d01 * p1[1] + d11 * t1[1])


def segment():
    sx, sy = 196.0, 236.0
    svg = Svg(372, 'One segment: a curve from StartPos to EndPos with its two tangents, the lane\'s left and right widths at each '
                   'end, and the point at Alpha 0.5 with its transform')

    def px(m):
        return sx + m[0] * SEG_PX_M, sy - m[1] * SEG_PX_M

    def edge(t, side):
        (x, y), (ux, uy) = hermite(t)
        w = SEG_LEFT_M if side > 0 else -SEG_RIGHT_M
        return px((x - uy * w, y + ux * w))
    ts = [i / SEG_SAMPLES for i in range(SEG_SAMPLES + 1)]
    svg.poly([edge(t, 1) for t in ts] + [edge(t, -1) for t in reversed(ts)], LANE)
    run = [px(hermite(t)[0]) for t in ts]
    svg.line(run, ACCENT, CURVE, ' stroke-linecap="round"')
    # the widths at both ends, the tangents
    for t in (0.0, 1.0):
        at = px(hermite(t)[0])
        for side in (1, -1):
            e = edge(t, side)
            svg.arrow([at, e], INK, LINE, 8, 7)
        u = hermite(t)[1]
        tip = (at[0] + u[0] * SEG_TANGENT_PX, at[1] - u[1] * SEG_TANGENT_PX)
        svg.arrow([at, tip], ACCENT, CURVE, 11, 9)
    start, end = px(hermite(0.0)[0]), px(hermite(1.0)[0])
    for p in (start, end):
        svg.ring(p, 4.5)
    # the transform at Alpha 0.5: X along the curve, Y across it to the right
    mid, u = hermite(0.5)
    m = px(mid)
    x_tip = (m[0] + u[0] * SEG_AXIS_PX, m[1] - u[1] * SEG_AXIS_PX)
    y_tip = (m[0] + u[1] * SEG_AXIS_PX, m[1] + u[0] * SEG_AXIS_PX)
    svg.arrow([m, x_tip], INK, 1.6, 8, 7)
    svg.arrow([m, y_tip], INK, 1.6, 8, 7)
    svg.text(x_tip[0] + 6, x_tip[1] + 4, ['X'], cls='k')
    svg.text(y_tip[0] + 8, y_tip[1] + 8, ['Y'], cls='k')
    svg.ring(m, 4.5)
    # the labels
    svg.callout(start, start[0] - 40, start[1] + 64, 'StartPos', ['the segment\'s start'], 'end', None)
    svg.callout(end, end[0] + 26, 44, 'EndPos', ['the next segment', 'starts here'])
    t_dot = (start[0] + hermite(0.0)[1][0] * SEG_TANGENT_PX * 0.55, start[1] - hermite(0.0)[1][1] * SEG_TANGENT_PX * 0.55)
    svg.callout(t_dot, t_dot[0] + 40, 44, 'Tangents', ['the direction at each end'])
    l_dot = ((start[0] + edge(0.0, 1)[0]) / 2, (start[1] + edge(0.0, 1)[1]) / 2)
    svg.callout(l_dot, start[0] - 40, l_dot[1] + 4, 'Left Width', ['to the lane\'s left edge'], 'end', start[0] - 22)
    r_dot = ((start[0] + edge(0.0, -1)[0]) / 2, (start[1] + edge(0.0, -1)[1]) / 2)
    svg.callout(r_dot, start[0] + 48, 340, 'Right Width', ['to its right edge'])
    svg.callout(m, m[0] + 60, 44, 'Alpha 0.5', ['the middle, with its transform'])
    svg.write('generate-blueprint-segment.svg')


MAKERS = [('exponent', exponent), ('curb-cut', curb_cut), ('lofting', lofting), ('lifecycle', lifecycle),
          ('segment', segment)]

if __name__ == '__main__':
    only = sys.argv[1:]
    os.makedirs(OUT, exist_ok=True)
    for name, make in MAKERS:
        if not only or name in only:
            make()
