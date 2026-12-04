"""Model figures of the user docs: a top view of a small MR Network document (`.mrn`) as a clean SVG with labels.

    python model_figure.py <name>.figure.json [--plugin <MetaRoad plugin folder>] [--out <file.svg>]

The spec (`<name>.figure.json`, beside its `.mrn`):

    {
      "network": "<name>.mrn",
      "frame": {"box": [west, south, east, north]} | {"fit": <margin m>} | {"at": "<address>", "margin": <m>},
      "width": 980,
      "out": "<the SVG, relative to the spec>",
      "draw": ["lanes", "lane-lines", "centre-lane", "reference-line", "offset-keys", "section-boundaries", "lane-numbers",
               "direction-arrows", "seams", "inside", "inside-lanes", "junction-outlines", "actors", "movements", "lane-arrows"],
      "highlight": ["<address>", ...],
      "axes": "<a point of a road: r:<road>@<s>,<t>>",
      "generate": {"lane": "<lane address>", "keys": [[<s>, <alpha>], ...], "segment": <m>, "dimension": [<n>, <t>],
                   "anchors": [<s>, [<alpha>, ...]], "widths": [<s>, <alpha>]},
      "labels":[{"target": "<address>" | [east, north], "title": "...", "text": ["...", "..."],
                  "side": "left" | "right" | "top" | "bottom"}]
    }

`axes` draws the road's two axes to a point: S along its reference line from the road's start to the point's station, with
a mark there, and R from that mark across to the point. `generate` draws a Generate attribute's run on one lane as the
build places it: its keys (station in metres, Alpha) as diamonds; with `segment` (Length Of Segment, metres) the run from
the first key to the lane's end cut into equal segments, one piece each, Alpha blended from key to key; `dimension` one
segment's length along S at a lateral offset t; `anchors` rings across the lane at a station, one an Alpha; `widths` Left
Width and Right Width, arrows from the anchor at a station and an Alpha to the lane's edges. Lanes are numbered as the editor and the docs number them: 1, 2, ...
on the right of the reference line, -1, -2, ... on the left.

Everything about the network -- reading the document, the lanes' edges in metres, section boundaries, seams, the inside's
roads, movements, addresses -- is the eyes' (`metaroad_eyes`, Python of the MetaRoad plugin, found by `--plugin` or the
environment variable METAROAD_PLUGIN). This file adds only the look of the docs' picture standard (docs/IMAGES.md,
"Diagrams and model figures"), the placing of labels and the writing of the SVG. The same spec gives the same bytes.

A layer a document cannot give is refused in one line with exit code 1, never drawn half: `movements` and `lane-arrows`
need the block `junction.movements` a document gets only from the editor; `junction-outlines` needs `junction.firstPlace`
(the eyes' outline of where a record is).
"""

import argparse
import json
import math
import os
import sys

# -- the canvas and the type (IMAGES.md: a 980 px canvas, title 15 px semibold, text 12.5 px) --------------------------------
REFERENCE_WIDTH_PX = 980        # every pixel size below is at this canvas width and scales with the spec's `width`
FONT_FAMILY = 'Segoe UI, system-ui, sans-serif'
TITLE_PX = 15.0
TEXT_PX = 12.5
LANE_NUMBER_PX = 11.0
TITLE_TO_TEXT_PX = 19.0         # baseline of the title to the first line of text
TEXT_LINE_PX = 16.0             # baseline to baseline of the text lines
TITLE_CHAR_EM = 0.56            # mean advance of a semibold character, in ems: the width a label is given
TEXT_CHAR_EM = 0.52             # the same of a regular character
LABEL_ASCENT_EM = 0.75          # a title's height above its baseline, in ems
TITLE_MIDDLE_EM = 0.32          # the middle of a title's lower-case letters above its baseline, where a leader ends
TEXT_DESCENT_EM = 0.3           # below the last baseline of a label
LANE_NUMBER_DROP_EM = 0.36      # a lane number's baseline below the lane's middle, to centre it
CARD_PAD_PX = 14.0              # white card around everything
GUTTER_GAP_PX = 34.0            # from the map's edge to a label in its gutter (the leader's elbow lives here)
LABEL_GAP_PX = 14.0             # the least room between two labels of one side
LEADER_STUB_PX = 12.0           # the leader's last, level run into a side label
LEADER_TO_TEXT_PX = 6.0         # from the leader's end to the label's text
LEADER_SLANT_PX = 26.0          # a top or bottom label stands this far right of its target, so its leader slants
LEADER_WIDTH_PX = 1.1
DOT_RADIUS_PX = 2.6
MAX_LABELS = 6
MAX_TEXT_LINES = 2
SIDES = ('left', 'right', 'top', 'bottom')

# -- the palette (IMAGES.md: the editor's own colours) -------------------------------------------------------------------------
WHITE = '#ffffff'
INK = '#1f2733'
INK_SECONDARY = '#5b6470'
ACCENT = '#1b6ca8'              # the site's brand colour (docs/source/conf.py, color-brand-primary)
ZONE_FILL = {'Driving': '#7fb2e8', 'Parking': '#b4c3d3', 'Sidewalk': '#8cc79a'}
REFERENCE_LINE = '#e8559a'
SEAM = '#f08a1c'
INSIDE_FILL = {'built': '#4fae69', 'assembled': '#8a63c9', 'none': '#9aa3ad'}
INSIDE_WALK_FILL = {'built': '#3f9558', 'assembled': '#7352b0'}     # a sidewalk of the inside, a shade darker
# The `actors` layer: each MetaRoad actor's lanes in a tint of its own, by the actors' order in the document; its sidewalks
# a shade darker.
ACTOR_FILL = ('#7fb2e8', '#f2b35e', '#a98bd9', '#6fbf85', '#e98fb0', '#9aa3ad')
ACTOR_WALK_SHADE = 0.82
DIM_OPACITY = 0.35              # what a highlight leaves out

# -- strokes and marks, px at the reference width ------------------------------------------------------------------------------
LANE_LINE_PX = 1.2
LANE_LINE_DASH = (9.0, 7.0)
LANE_LINE_OPACITY = 0.9
CENTRE_LANE_PX = 2.0
OFFSET_KEY_RADIUS_PX = 5.0
OFFSET_KEY_RING_PX = 1.6
AXIS_PX = 2.2                   # R, and the mark where S ends
AXIS_BAND_PX = 9.0              # S, a band along the reference line
AXIS_BAND_OPACITY = 0.6
AXIS_HEAD_LONG_PX = 11.0
AXIS_HEAD_WIDE_PX = 9.0
AXIS_MARK_PX = 16.0             # the mark across the reference line where S ends, from the far side to R's start, doubled
AXIS_STEP_M = 0.25              # S is drawn through the reference line's points this far apart
REFERENCE_LINE_PX = 1.6
BOUNDARY_PX = 1.4
BOUNDARY_DASH = (5.0, 4.0)
SEAM_PX = 5.0
MOVEMENT_PX = 2.2
HIGHLIGHT_OUTLINE_PX = 2.0
OUTLINE_PX = 3.0                # a junction's outline in the colour of its state
FILL_SEAL_PX = 1.0
DIRECTION_ARROW_LONG_PX = 14.0  # a direction arrow's length along the lane
DIRECTION_ARROW_WIDE_PX = 10.0
DIRECTION_ARROW_MIN_LANE_PX = 60.0   # a lane piece shorter than this on the canvas gets no direction arrow
DIRECTION_ARROWS_AT = (0.2, 0.8)     # where along a lane piece its direction arrows stand (its number is at the middle)
LANE_TARGET_AT = 0.65                # where along its longest piece a label's leader ends on a lane
LANE_ARROW_LONG_PX = 22.0       # a lane arrow's stem and branches, before the junction
LANE_ARROW_SETBACK_PX = 10.0    # from the lane's end to the arrow's tip
LANE_ARROW_PX = 2.2
LANE_NUMBER_ROOM_PX = 12.0      # the least width of a lane on the canvas its number is written in
GENERATE_PIECE_PX = 5.0         # a generated piece (a guardrail's run) along its segment
GENERATE_PIECE_GAP_PX = 2.5     # left open at each end of a piece, so the pieces read one by one
GENERATE_PIECE_SAMPLES = 24     # stations a piece is drawn through
GENERATE_KNOT_PX = 16.0         # the tick across the run where two segments meet
GENERATE_KEY_PX = 6.5           # a key's diamond, half its diagonal (as the attribute diagrams draw a key)
DIMENSION_TICK_PX = 10.0        # the ticks at the ends of a dimension line
COORDINATE_PLACES = 2           # an SVG coordinate's decimals

# Zones a lane line is drawn between (two neighbours both of one of them) and a direction arrow is drawn on.
TRAFFIC_ZONES = ('Driving',)
# Records that are a seam alone, where a road goes on (MR Network's derived `junction.kind`): no inside to tint, no
# movements or lane arrows of a junction.
SEAM_ONLY_KINDS = ('link',)
# Records whose movements need an inside: one without is a junction not built (a `direct` record joins its roads at seams).
INSIDE_KINDS = ('junction',)
# The layers a spec may draw, in the order they are painted.
LAYERS = ('lanes', 'inside', 'inside-lanes', 'actors','lane-lines', 'centre-lane', 'reference-line', 'offset-keys', 'section-boundaries',
          'seams', 'junction-outlines', 'movements', 'lane-arrows', 'direction-arrows', 'lane-numbers')
SPEC_SUFFIX = '.figure.json'
SPEC_KEYS = {'network', 'frame', 'width', 'out', 'draw', 'highlight', 'axes', 'generate', 'labels'}
GENERATE_KEYS = {'lane', 'keys', 'segment', 'dimension', 'anchors', 'widths'}
# A lane's short name in an address (MR Network: side and number) and its sign in the docs' numbering.
LANE_SIGN = {'R': '', 'L': '−'}
LABEL_KEYS = {'target', 'title', 'text', 'side'}
# The movements' `turn` (MR Network: straight, left, right, uTurn) as a lane arrow's branch: points along the travel (u)
# and to its left (v), in lane-arrow lengths, from the stem's top.
TURN_BRANCH = {
    'straight': ((0.0, 0.0), (0.55, 0.0)),
    'left': ((0.0, 0.0), (0.25, 0.05), (0.35, 0.4)),
    'right': ((0.0, 0.0), (0.25, -0.05), (0.35, -0.4)),
    'uTurn': ((0.0, 0.0), (0.2, 0.0), (0.25, 0.2), (0.05, 0.35), (-0.25, 0.35)),
}
ARROW_HEAD_LONG = 0.22          # a lane arrow's head, in lane-arrow lengths
ARROW_HEAD_WIDE = 0.16


class Refused(Exception):
    """A spec or a document this tool cannot draw: one line, said as it is."""


def eyes_from(plugin):
    """The eyes' modules, from the plugin's Content/Python (and its project's installed packages, where present)."""
    if not plugin:
        raise Refused('no MetaRoad plugin named: give --plugin <folder> or set METAROAD_PLUGIN')
    python = os.path.join(plugin, 'Content', 'Python')
    if not os.path.isdir(os.path.join(python, 'metaroad_eyes')):
        raise Refused('%s holds no metaroad_eyes under Content/Python' % plugin)
    packages = os.path.join(plugin, '..', '..', 'Saved', 'MetaRoad', 'Eyes', 'Python', 'site-packages')
    for path in (python, os.path.normpath(packages)):
        if os.path.isdir(path) and path not in sys.path:
            sys.path.insert(0, path)
    import metaroad_eyes.features as features
    import metaroad_eyes.features_roads as roads
    import metaroad_eyes.frame as frame
    import metaroad_eyes.network as network
    import metaroad_eyes.places as places
    import metaroad_eyes.render_selection as selection
    import metaroad_eyes.spec as spec
    from metaroad_eyes.refusal import InWords
    return argparse.Namespace(features=features, roads=roads, frame=frame, network=network, places=places,
                              selection=selection, spec=spec, InWords=InWords)


# -- the spec -------------------------------------------------------------------------------------------------------------------

def read_spec(path):
    with open(path, encoding='utf-8') as f:
        spec = json.load(f)
    unknown = sorted(set(spec) - SPEC_KEYS)
    if unknown:
        raise Refused('%s: unknown member(s) %s -- a spec holds %s' % (path, ', '.join(unknown), ', '.join(sorted(SPEC_KEYS))))
    if 'network' not in spec or 'frame' not in spec:
        raise Refused('%s: a spec names its `network` and its `frame`' % path)
    bad = [d for d in spec.get('draw', []) if d not in LAYERS]
    if bad:
        raise Refused('%s: unknown layer(s) %s -- the layers are %s' % (path, ', '.join(bad), ', '.join(LAYERS)))
    labels = spec.get('labels', [])
    if len(labels) > MAX_LABELS:
        raise Refused('%s: %d labels -- a figure holds %d at most (IMAGES.md); make it two figures'
                      % (path, len(labels), MAX_LABELS))
    for i, label in enumerate(labels):
        where = '%s: label %d' % (path, i + 1)
        if set(label) - LABEL_KEYS or not {'target', 'title', 'side'} <= set(label):
            raise Refused('%s holds target, title, side and an optional text, not %s' % (where, ', '.join(sorted(label))))
        if label['side'] not in SIDES:
            raise Refused('%s: side %r is one of %s' % (where, label['side'], ', '.join(SIDES)))
        text = label.get('text', [])
        if isinstance(text, str) or len(text) > MAX_TEXT_LINES:
            raise Refused('%s: text is a list of at most %d lines' % (where, MAX_TEXT_LINES))
    gen = spec.get('generate')
    if gen is not None:
        if not isinstance(gen, dict) or 'lane' not in gen or set(gen) - GENERATE_KEYS:
            raise Refused('%s: generate holds a lane and any of %s' % (path, ', '.join(sorted(GENERATE_KEYS - {'lane'}))))
        stations = [float(s) for s, _ in gen.get('keys', [])]
        if stations != sorted(set(stations)) or (('segment' in gen or 'dimension' in gen) and not stations):
            raise Refused('%s: generate: the keys stand in growing stations, and a segment needs them' % path)
    return spec


def area_of(spec, net, eyes):
    """The frame's box in metres: as given, the whole network grown by a margin, or the box of an address grown by one."""
    frame = spec['frame']
    if 'box' in frame:
        return tuple(float(v) for v in frame['box'])
    if 'fit' in frame:
        w, s, e, n = eyes.features.network_extent(net)
        grow = float(frame['fit'])
    elif 'at' in frame:
        (w, s, e, n), _ = eyes.frame.extent_of(net, frame['at'])
        grow = float(frame.get('margin', 0.0))
    else:
        raise Refused('the frame is {"box": [w, s, e, n]}, {"fit": margin} or {"at": address, "margin": m}')
    return w - grow, s - grow, e + grow, n + grow


# -- the SVG --------------------------------------------------------------------------------------------------------------------

def num(v):
    text = ('%.*f' % (COORDINATE_PLACES, v)).rstrip('0').rstrip('.')
    return '0' if text in ('-0', '') else text


def esc(text):
    return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def path_of(points, closed=False):
    d = 'M' + ' L'.join('%s,%s' % (num(x), num(y)) for x, y in points)
    return d + (' Z' if closed else '')


class Figure:
    """The canvas: the map's projection (metres -> px), the elements in painting order, the highlight's verdict per row."""

    def __init__(self, area, k, origin, scale, highlight):
        self.west, self.south, self.east, self.north = area
        self.k = k                  # px sizes of the standard -> this canvas
        self.ox, self.oy = origin   # the map's top left on the canvas
        self.scale = scale          # canvas px a metre
        self.highlight = highlight  # render_selection.Highlight, None without one
        self.out = []

    def px(self, xy):
        return (self.ox + (xy[0] - self.west) * self.scale, self.oy + (self.north - xy[1]) * self.scale)

    def pxs(self, points):
        return [self.px(p) for p in points]

    def held(self, row):
        return None if self.highlight is None or row is None else self.highlight.holds(row)

    def add(self, element, row=None):
        """An element; dimmed where a highlight leaves its row out."""
        if row is not None and self.held(row) is False:
            element = element.replace('<', '<g opacity="%s"><' % num(DIM_OPACITY), 1) + '</g>'
        self.out.append(element)


def fill(fig, points, colour, row):
    """An area; outlined in its own colour, thinly, so two areas that share an edge show no hairline of the background."""
    held = fig.held(row)
    colour = ACCENT if held else colour
    width = HIGHLIGHT_OUTLINE_PX if held else FILL_SEAL_PX
    fig.add('<path d="%s" fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>'
            % (path_of(fig.pxs(points), True), colour, colour, num(width * fig.k)), row)


def stroke(fig, points, colour, width, row, extra=''):
    colour = ACCENT if fig.held(row) else colour
    fig.add('<path d="%s" fill="none" stroke="%s" stroke-width="%s"%s/>'
            % (path_of(fig.pxs(points)), colour, num(width * fig.k), extra), row)


def arrow_head(fig, tip, direction, long_m, wide_m, colour, row):
    """A filled triangle in plan: its tip, the unit direction it points, its length and width in metres."""
    ux, uy = direction
    vx, vy = -uy, ux
    base = (tip[0] - ux * long_m, tip[1] - uy * long_m)
    corners = [tip, (base[0] + vx * wide_m / 2, base[1] + vy * wide_m / 2), (base[0] - vx * wide_m / 2, base[1] - vy * wide_m / 2)]
    fig.add('<path d="%s" fill="%s"/>' % (path_of(fig.pxs(corners), True), colour), row)


def unit(dx, dy):
    n = math.hypot(dx, dy)
    return (dx / n, dy / n) if n > 0 else (0.0, 0.0)


def length_of(points):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:]))


def point_along(points, fraction):
    """The point at a fraction of a line's length, and the line's direction there."""
    left = length_of(points) * fraction
    for a, b in zip(points, points[1:]):
        step = math.hypot(b[0] - a[0], b[1] - a[1])
        if left <= step or b is points[-1]:
            u = unit(b[0] - a[0], b[1] - a[1])
            return (a[0] + u[0] * left, a[1] + u[1] * left), u
        left -= step


# -- the layers: each reads the eyes' features and draws them ---------------------------------------------------------------

def inside_roads(net):
    """{road id: the state of the inside it is a road of} -- built or assembled (the record's `interior`)."""
    return {rid: ('assembled' if j.interior == 'assembled' else 'built') for j in net.junctions for rid in j.interior_roads}


def zone_fill(piece, source):
    colour = ZONE_FILL.get(piece.zone)
    if colour is None:
        raise Refused("the lane %s is of the zone '%s', which has no colour in the docs' palette (IMAGES.md: %s)"
                      % (source.rows[piece.row]['address'], piece.zone, ', '.join(ZONE_FILL)))
    return colour


def outline(piece):
    return [tuple(p) for p in piece.inner[:, :2]] + [tuple(p) for p in piece.outer[::-1, :2]]


def draw_lanes(fig, source, ctx):
    for p in source.pieces:
        if p.road.id not in ctx.inside:
            fill(fig, outline(p), zone_fill(p, source), p.row)


def draw_inside(fig, source, ctx):
    """The inside of each junction tinted by its state: the roads of a built or an assembled inside, lane by lane. A junction
    not built has nothing inside and stays empty: `junction-outlines` says where it is."""
    for p in source.pieces:
        state = ctx.inside.get(p.road.id)
        if state is not None:
            zone_fill(p, source)
            colour = INSIDE_WALK_FILL[state] if p.zone == 'Sidewalk' else INSIDE_FILL[state]
            fill(fig, outline(p), colour, p.row)


def draw_inside_lanes(fig, source, ctx):
    """The roads of every inside lane by lane in their zones' colours, as `lanes` draws the others -- where the curb's turn
    is the point, not the state. Traffic lanes first, so a corner's curb lanes lie on top where the turns overlap."""
    pieces = [p for p in source.pieces if p.road.id in ctx.inside]
    for p in sorted(pieces, key=lambda p: p.zone not in TRAFFIC_ZONES):
        fill(fig, outline(p), zone_fill(p, source), p.row)


def draw_lane_lines(fig, source, ctx):
    """A dashed white line between two neighbouring lanes of a traffic zone, outside a junction's inside."""
    by_slot = {(p.road.id, p.span.index, p.side, p.number): p for p in source.pieces}
    dash = ' stroke-dasharray="%s %s" opacity="%s"' % (num(LANE_LINE_DASH[0] * fig.k), num(LANE_LINE_DASH[1] * fig.k),
                                                       num(LANE_LINE_OPACITY))
    for p in source.pieces:
        outer = by_slot.get((p.road.id, p.span.index, p.side, p.number + 1))
        if p.road.id in ctx.inside or outer is None or p.zone not in TRAFFIC_ZONES or outer.zone not in TRAFFIC_ZONES:
            continue
        stroke(fig, [tuple(q) for q in p.outer[:, :2]], WHITE, LANE_LINE_PX, p.row, dash)


def draw_centre_lane(fig, source, ctx):
    """The centre lane, the line between the left and the right lanes (the offset line): the inner edge of the right lane 1,
    or of the left lane 1 where a span has no right lanes -- as the eyes draw the lane edges."""
    right = {(p.road.id, p.span.index) for p in source.pieces if p.side == 'right'}
    for p in source.pieces:
        if p.road.id in ctx.inside or p.number != 1:
            continue
        if p.side == 'right' or (p.road.id, p.span.index) not in right:
            stroke(fig, [tuple(q) for q in p.inner[:, :2]], WHITE, CENTRE_LANE_PX, p.row, ' stroke-linecap="round"')


def draw_offset_keys(fig, source, ctx):
    """Each key of a road's offset, a ring on the centre lane at the key's station."""
    for road in source.in_frame:
        for key in road.geometry().layout.offset.keys:
            at = fig.px(offset_key_point(source, road, key, ctx.eyes))
            fig.add('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="%s"/>'
                    % (num(at[0]), num(at[1]), num(OFFSET_KEY_RADIUS_PX * fig.k), WHITE, INK, num(OFFSET_KEY_RING_PX * fig.k)),
                    source.road_rows[road.id])


def offset_key_point(source, road, key, eyes):
    """Where a key of the offset stands: its station, its value across (MR Network: the offset is to the left)."""
    return eyes.roads.point_of(source, road, float(key['s']), float(key['value']))


def road_point(source, address, eyes, where):
    """A point a point address names (`r:<road>@<s>,<t>`, t to the left): (the road, s, t, east and north)."""
    try:
        point = source.book.parse(address)
    except (ValueError, KeyError) as e:
        raise Refused('%s: %r names nothing in this document: %s' % (where, address, e))
    if point['kind'] != 'point':
        raise Refused('%s: %r is no point of a road -- r:<road>@<s>,<t>' % (where, address))
    road = source.net.road_by_id[point['road']]
    s, t = float(point['s']), float(point['t'])
    return road, s, t, eyes.roads.point_of(source, road, s, t)


def draw_axes(fig, source, address, eyes):
    """S along the reference line from the road's start to the point's station -- a see-through band, so the line shows
    through it -- with a mark across there, and R from the mark to the point: the road's two axes, in the accent colour."""
    road, s, t, end = road_point(source, address, eyes, 'axes')
    steps = max(2, int(math.ceil(s / AXIS_STEP_M)) + 1)
    line = [eyes.roads.point_of(source, road, s * i / (steps - 1), 0.0) for i in range(steps)]
    long_m, wide_m = AXIS_HEAD_LONG_PX * fig.k / fig.scale, AXIS_HEAD_WIDE_PX * fig.k / fig.scale
    mark = AXIS_MARK_PX * fig.k / fig.scale / 2
    origin = line[-1]
    across = unit(end[0] - origin[0], end[1] - origin[1])
    along = unit(origin[0] - line[-2][0], origin[1] - line[-2][1])
    ends = ' stroke-linecap="round"'
    stroke(fig, line[:-1] + [(origin[0] - along[0] * long_m, origin[1] - along[1] * long_m)], ACCENT, AXIS_BAND_PX, None,
           ' stroke-linecap="butt" stroke-linejoin="round" opacity="%s"' % num(AXIS_BAND_OPACITY))
    arrow_head(fig, origin, along, long_m, wide_m * 1.4, ACCENT, None)
    start = unit(line[1][0] - line[0][0], line[1][1] - line[0][1])
    stroke(fig, [(line[0][0] - start[1] * mark, line[0][1] + start[0] * mark),
                 (line[0][0] + start[1] * mark, line[0][1] - start[0] * mark)], ACCENT, AXIS_PX, None, ends)
    stroke(fig, [(origin[0] - across[0] * mark, origin[1] - across[1] * mark), origin], ACCENT, AXIS_PX, None, ends)
    stroke(fig, [origin, (end[0] - across[0] * long_m * 0.5, end[1] - across[1] * long_m * 0.5)], ACCENT, AXIS_PX, None,
           ends)
    arrow_head(fig, end, across, long_m, wide_m, ACCENT, None)


def draw_generate(fig, source, gen, eyes):
    """A Generate attribute's run on one lane, where the build puts it: the anchor at Alpha across the lane (0 its inner
    edge, 1 its outer), Alpha blended between two keys by a smoothstep as MetaRoad blends a key's numbers; the run from the
    first key to the lane's end cut into round(length / Length Of Segment) equal segments, a piece along each. The lane's
    edges at a station are the eyes' exact ones."""
    pieces = [p for p in source.pieces if source.rows[p.row]['address'] == gen['lane']]
    if not pieces:
        raise Refused('generate: the lane %r is not in this frame' % gen['lane'])
    road = pieces[0].road

    def edges(s):
        for p in pieces:
            if p.s[0] <= s <= p.s[-1]:
                inner, outer = eyes.roads.lane_at(source, p.road, p.span, p.side, p.number, s)[:2]
                return tuple(inner[:2]), tuple(outer[:2])
        raise Refused('generate: the lane %s has no station %s m' % (gen['lane'], num(s)))

    def anchor(s, alpha):
        inner, outer = edges(s)
        return inner[0] + alpha * (outer[0] - inner[0]), inner[1] + alpha * (outer[1] - inner[1])

    keys = [(float(s), float(a)) for s, a in gen.get('keys', [])]

    def alpha_at(s):
        for (s0, a0), (s1, a1) in zip(keys, keys[1:]):
            if s <= s1:
                u = min(max((s - s0) / (s1 - s0), 0.0), 1.0)
                return a0 + (a1 - a0) * u * u * (3.0 - 2.0 * u)
        return keys[-1][1]

    def stations(s0, s1, count):
        return [s0 + (s1 - s0) * i / count for i in range(count + 1)]

    gap_m, half_m = GENERATE_PIECE_GAP_PX * fig.k / fig.scale, GENERATE_KNOT_PX * fig.k / fig.scale / 2
    if 'segment' in gen:
        start, end = keys[0][0], max(float(p.s[-1]) for p in pieces)
        knots = stations(start, end, max(1, int(round((end - start) / float(gen['segment'])))))
        for s0, s1 in zip(knots, knots[1:]):
            run = [anchor(s, alpha_at(s)) for s in stations(s0 + gap_m, s1 - gap_m, GENERATE_PIECE_SAMPLES)]
            stroke(fig, run, INK_SECONDARY, GENERATE_PIECE_PX, None, ' stroke-linecap="butt" stroke-linejoin="round"')
        for s in knots:
            at, (inner, outer) = anchor(s, alpha_at(s)), edges(s)
            u = unit(outer[0] - inner[0], outer[1] - inner[1])
            stroke(fig, [(at[0] - u[0] * half_m, at[1] - u[1] * half_m), (at[0] + u[0] * half_m, at[1] + u[1] * half_m)],
                   INK, BOUNDARY_PX, None)
        if 'dimension' in gen:
            n, t = int(gen['dimension'][0]), float(gen['dimension'][1])
            if not 1 <= n < len(knots):
                raise Refused('generate: dimension %d -- the run has segments 1 to %d' % (n, len(knots) - 1))
            line = [eyes.roads.point_of(source, road, s, t) for s in stations(knots[n - 1], knots[n], GENERATE_PIECE_SAMPLES)]
            stroke(fig, line, INK, LEADER_WIDTH_PX, None)
            tick = DIMENSION_TICK_PX * fig.k / fig.scale / 2
            for s in (knots[n - 1], knots[n]):
                stroke(fig, [eyes.roads.point_of(source, road, s, t - tick), eyes.roads.point_of(source, road, s, t + tick)],
                       INK, LEADER_WIDTH_PX, None)
    for s, a in keys:
        x, y = fig.px(anchor(s, a))
        d = GENERATE_KEY_PX * fig.k
        fig.add('<path d="%s" fill="%s"/>' % (path_of([(x, y - d), (x + d, y), (x, y + d), (x - d, y)], True), INK))
    if 'widths' in gen:
        s, a = float(gen['widths'][0]), float(gen['widths'][1])
        origin, long_m, wide_m = anchor(s, a), AXIS_HEAD_LONG_PX * fig.k / fig.scale, AXIS_HEAD_WIDE_PX * fig.k / fig.scale
        ringed = gen.get('anchors', [None, []])
        for edge, alpha in zip(edges(s), (0.0, 1.0)):
            u = unit(edge[0] - origin[0], edge[1] - origin[1])
            # An anchor's ring at the edge keeps the arrow's tip on its rim, not under it.
            back = (OFFSET_KEY_RADIUS_PX + OFFSET_KEY_RING_PX) * fig.k / fig.scale \
                if ringed[0] is not None and float(ringed[0]) == s and alpha in [float(r) for r in ringed[1]] else 0.0
            tip = (edge[0] - u[0] * back, edge[1] - u[1] * back)
            stroke(fig, [origin, (tip[0] - u[0] * long_m * 0.5, tip[1] - u[1] * long_m * 0.5)], ACCENT, AXIS_PX, None)
            arrow_head(fig, tip, u, long_m, wide_m, ACCENT, None)
    if 'anchors' in gen:
        s = float(gen['anchors'][0])
        for a in gen['anchors'][1]:
            x, y = fig.px(anchor(s, float(a)))
            fig.add('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="%s"/>'
                    % (num(x), num(y), num(OFFSET_KEY_RADIUS_PX * fig.k), WHITE, INK, num(OFFSET_KEY_RING_PX * fig.k)))


def draw_reference_line(fig, source, ctx):
    """The reference line of every road of the network outside an inside; a decoration's (a painted shape) is not a road's."""
    fs = source.features('centre', '/draw/reference-line')
    for f in range(len(fs)):
        if fs.props['role'][f] == 'network' and source.rows[fs.rows[f]]['address'] not in ctx.inside_addresses:
            stroke(fig, [tuple(q) for q in fs.points[f]], REFERENCE_LINE, REFERENCE_LINE_PX, fs.rows[f])


def draw_section_boundaries(fig, source, ctx):
    fs = source.features('boundaries', '/draw/section-boundaries')
    dash = ' stroke-dasharray="%s %s"' % (num(BOUNDARY_DASH[0] * fig.k), num(BOUNDARY_DASH[1] * fig.k))
    for f in range(len(fs)):
        stroke(fig, [tuple(q) for q in fs.points[f]], INK, BOUNDARY_PX, fs.rows[f], dash)


def draw_seams(fig, source, ctx):
    fs = source.features('seams', '/draw/seams')
    for f in range(len(fs)):
        stroke(fig, [tuple(q) for q in fs.points[f]], SEAM, SEAM_PX, fs.rows[f], ' stroke-linecap="round"')


def draw_junction_outlines(fig, source, ctx):
    """Each junction's outline (the eyes' outline of where a record is) in the colour of its state, as Junction mode draws
    it: built, assembled, not built. A seam alone (a joint) has none."""
    fs = source.features('junctions', '/draw/junction-outlines')
    for f in range(len(fs)):
        if fs.props['kind'][f] in INSIDE_KINDS:
            points = [tuple(q) for q in fs.points[f]]
            stroke(fig, points + points[:1], INSIDE_FILL[fs.props['interior'][f]], OUTLINE_PX, fs.rows[f],
                   ' stroke-linejoin="round"')


def draw_actors(fig, source, ctx):
    """Every lane, a junction's inside too, in the tint of its MetaRoad actor (ACTOR_FILL); the lanes layer left out."""
    actors = sorted({p.road.actor for p in source.pieces})
    if len(actors) > len(ACTOR_FILL):
        raise Refused('actors: %d actors in the frame, the layer tints %d' % (len(actors), len(ACTOR_FILL)))
    for p in source.pieces:
        zone_fill(p, source)
        colour = ACTOR_FILL[actors.index(p.road.actor)]
        if p.zone == 'Sidewalk':
            colour = '#%02x%02x%02x' % tuple(int(int(colour[i:i + 2], 16) * ACTOR_WALK_SHADE) for i in (1, 3, 5))
        fill(fig, outline(p), colour, p.row)


def through_junctions(source, layer):
    """The eyes' movements and the indices of those through a junction -- not across a link, a seam where a road goes on --
    out of a traffic lane: a sidewalk's way round a corner has no lane arrow and is no movement of the docs' pictures."""
    fs = source.features('movements', layer)
    kept = []
    for f in range(len(fs)):
        records = [source.net.junction_by_id[i] for what, i in source.row_objects[fs.rows[f]][0] if what == 'junction']
        if fs.props['zone'][f] in TRAFFIC_ZONES and any(r.kind not in SEAM_ONLY_KINDS for r in records):
            kept.append(f)
    return fs, kept


def draw_movements(fig, source, ctx):
    """Every movement through a junction, from the eyes' curve (a line) with a head where it ends; one across a seam (a
    point) as a head alone, along its heading."""
    fs, kept = through_junctions(source, '/draw/movements')
    long_m, wide_m = ctx.metres(LANE_ARROW_LONG_PX * ARROW_HEAD_LONG), ctx.metres(LANE_ARROW_LONG_PX * ARROW_HEAD_WIDE * 2)
    for f in kept:
        points = [tuple(q) for q in fs.points[f]]
        if fs.geometry[f] == 'line':
            tip = points[-1]
            direction = unit(tip[0] - points[-2][0], tip[1] - points[-2][1])
            stroke(fig, points[:-1] + [(tip[0] - direction[0] * long_m * 0.5, tip[1] - direction[1] * long_m * 0.5)],
                   WHITE, MOVEMENT_PX, fs.rows[f], ' stroke-linecap="round"')
        else:
            tip = points[0]
            heading = math.radians(fs.props['heading'][f])
            direction = (math.cos(heading), math.sin(heading))
        arrow_head(fig, tip, direction, long_m, wide_m, ACCENT if fig.held(fs.rows[f]) else WHITE, fs.rows[f])


def draw_lane_arrows(fig, source, ctx):
    """A lane arrow before the junction on every lane a movement leaves by: one branch a turn of its movements."""
    places = ctx.eyes.places
    fs, kept = through_junctions(source, '/draw/lane-arrows')
    ends = {}
    for f in kept:
        pair = source.book.parse(source.rows[fs.rows[f]]['address'])
        at = places.lane_end_at(source.book, pair['from'])
        key = (id(at.lane), at.high)
        entry = ends.setdefault(key, [at, set(), fs.rows[f]])
        entry[1].add(fs.props['turn'][f])
    size = ctx.metres(LANE_ARROW_LONG_PX)
    for key in sorted(ends, key=lambda k: (ends[k][2], k[1])):
        at, turns, row = ends[key]
        u = places.shape_of(at).travel
        v = (-u[1], u[0])
        tip = (at.point[0] - u[0] * ctx.metres(LANE_ARROW_SETBACK_PX), at.point[1] - u[1] * ctx.metres(LANE_ARROW_SETBACK_PX))
        top = (tip[0] - u[0] * size * 0.55, tip[1] - u[1] * size * 0.55)

        def plan(a, b):
            return (top[0] + (u[0] * a + v[0] * b) * size, top[1] + (u[1] * a + v[1] * b) * size)

        stem = [plan(-0.45, 0.0), plan(0.0, 0.0)]
        stroke(fig, stem, WHITE, LANE_ARROW_PX, row, ' stroke-linecap="round"')
        for turn in sorted(turns):
            branch = [plan(a, b) for a, b in TURN_BRANCH[turn]]
            end, before = branch[-1], branch[-2]
            direction = unit(end[0] - before[0], end[1] - before[1])
            stroke(fig, branch, WHITE, LANE_ARROW_PX, row, ' stroke-linejoin="round" stroke-linecap="round"')
            arrow_head(fig, (end[0] + direction[0] * size * ARROW_HEAD_LONG * 0.6, end[1] + direction[1] * size * ARROW_HEAD_LONG * 0.6),
                       direction, size * ARROW_HEAD_LONG, size * ARROW_HEAD_WIDE * 2, WHITE, row)


def draw_direction_arrows(fig, source, ctx):
    """A white arrow at the middle of each traffic lane piece outside an inside, along its direction of travel (the eyes'
    lane axes run that way)."""
    fs = source.features('lane-axes', '/draw/direction-arrows')
    long_m, wide_m = ctx.metres(DIRECTION_ARROW_LONG_PX), ctx.metres(DIRECTION_ARROW_WIDE_PX)
    for f in range(len(fs)):
        row = fs.rows[f]
        if fs.props['zone'][f] not in TRAFFIC_ZONES or source.rows[row]['road'] in ctx.inside_addresses:
            continue
        points = [tuple(q) for q in fs.points[f][:, :2]]
        if length_of(points) * fig.scale < DIRECTION_ARROW_MIN_LANE_PX * fig.k:
            continue
        for fraction in DIRECTION_ARROWS_AT:
            at, direction = point_along(points, fraction)
            tip = (at[0] + direction[0] * long_m / 2, at[1] + direction[1] * long_m / 2)
            arrow_head(fig, tip, direction, long_m, wide_m, WHITE, row)


def draw_lane_numbers(fig, source, ctx):
    """Each lane piece's number (1, -2, ...: LANE_SIGN) at its middle, outside an inside; a lane too narrow on the canvas is
    refused."""
    fs = source.features('lane-labels', '/draw/lane-numbers')
    for f in range(len(fs)):
        row = fs.rows[f]
        if source.rows[row]['road'] in ctx.inside_addresses:
            continue
        anchor, inner, outer = fig.pxs([tuple(q) for q in fs.points[f][:3]])
        room = math.hypot(outer[0] - inner[0], outer[1] - inner[1])
        if room < LANE_NUMBER_ROOM_PX * fig.k:
            raise Refused('lane-numbers: the lane %s is %s px wide on the canvas, its number needs %s -- a smaller frame, a '
                          'wider canvas, or no lane numbers' % (source.rows[row]['address'], num(room),
                                                                num(LANE_NUMBER_ROOM_PX * fig.k)))
        fig.add('<text x="%s" y="%s" class="n" text-anchor="middle"%s>%s</text>'
                % (num(anchor[0]), num(anchor[1] + LANE_NUMBER_PX * fig.k * LANE_NUMBER_DROP_EM),
                   ' fill="%s"' % WHITE if fig.held(row) else '', esc(signed(fs.texts[f]))), row)


def signed(name):
    """A lane's short name in an address (R2, L1) as the docs number it (2, -1)."""
    return LANE_SIGN[name[0]] + name[1:]


DRAW = {'lanes': draw_lanes, 'inside': draw_inside, 'inside-lanes': draw_inside_lanes, 'lane-lines': draw_lane_lines, 'centre-lane': draw_centre_lane,
        'reference-line': draw_reference_line, 'offset-keys': draw_offset_keys,
        'section-boundaries': draw_section_boundaries, 'seams': draw_seams, 'junction-outlines': draw_junction_outlines,
        'actors': draw_actors, 'movements': draw_movements,
        'lane-arrows': draw_lane_arrows, 'direction-arrows': draw_direction_arrows, 'lane-numbers': draw_lane_numbers}


# -- labels ---------------------------------------------------------------------------------------------------------------------

def mean(points):
    return (sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))


def target_point(target, source, eyes, where):
    """The point in metres a label's leader ends on: a point as given; an address by the eyes' features of what it names --
    a road or its reference line at its label's place, a lane on its middle line past its number, a boundary or a seam at
    its middle, a junction at the middle of its seams, a movement at the middle of its curve, a point of a road where it
    is, a key of a road's offset where it stands."""
    if isinstance(target, list):
        return float(target[0]), float(target[1])
    try:
        parsed = source.book.parse(target)
    except (ValueError, KeyError) as e:
        raise Refused('%s: %r names nothing in this document: %s' % (where, target, e))
    kind = parsed['kind']
    if kind == 'point':
        return road_point(source, target, eyes, where)[3]
    if kind == 'key' and parsed['curve'] == 'offset':
        road = source.net.road_by_id[parsed['road']]
        key = [k for k in road.geometry().layout.offset.keys if float(k['s']) == float(parsed['s'])][0]
        return offset_key_point(source, road, key, eyes)
    held = eyes.selection.Highlight([target], source)
    if held.resolve():
        raise Refused('%s: %r: nothing of it is in this frame' % (where, target))
    if kind == 'junction':
        record = source.book.parse(target)['junction']
        fs = source.features('seams', where)
        points = [mean(fs.points[f]) for f in range(len(fs)) if source.rows[fs.rows[f]].get('junction') == record]
        if points:
            return mean(points)
        raise Refused('%s: the junction %s has no seam in this frame' % (where, target))
    if kind == 'lane':
        fs = source.features('lane-axes', where)
        pieces = [[tuple(q) for q in fs.points[f][:, :2]] for f in range(len(fs)) if held.holds(fs.rows[f])]
        return point_along(max(pieces, key=length_of), LANE_TARGET_AT)[0]
    types = {'road': ('road-labels',), 'centre': ('road-labels',), 'place': ('boundaries', 'seams'),
             'approach': ('seams',), 'pair': ('movements', 'links')}.get(kind)
    if types is None:
        raise Refused('%s: %r names a %s -- a label stands on a road, a lane, a reference line, a place, a seam, a junction, '
                      'a movement, a point of a road, a key of an offset or a point' % (where, target, kind))
    for name in types:
        fs = source.features(name, where)
        for f in range(len(fs)):
            if held.holds(fs.rows[f]):
                points = [tuple(q) for q in fs.points[f]]
                return points[0] if fs.geometry[f] in ('label', 'point') else mean(points[:1] + points[-1:])
    raise Refused('%s: %r: nothing of it is in this frame' % (where, target))


def text_width(label, k):
    widths = [len(label['title']) * TITLE_PX * TITLE_CHAR_EM] + [len(t) * TEXT_PX * TEXT_CHAR_EM for t in label.get('text', [])]
    return max(widths) * k


def label_height(label, k):
    return (TITLE_PX * LABEL_ASCENT_EM + TITLE_TO_TEXT_PX * bool(label.get('text')) +
            TEXT_LINE_PX * max(0, len(label.get('text', [])) - 1) + TEXT_PX * TEXT_DESCENT_EM) * k


def spread(wanted, sizes, low, high, gap):
    """Starts of blocks along one axis, each as near its wanted start as the order, the gap and the bounds allow."""
    starts, at = [], low
    for want, size in zip(wanted, sizes):
        at = max(want, at)
        starts.append(at)
        at += size + gap
    over = starts[-1] + sizes[-1] - high if starts else 0
    if over > 0:
        for i in range(len(starts) - 1, -1, -1):
            limit = high - sizes[i] if i == len(starts) - 1 else starts[i + 1] - gap - sizes[i]
            starts[i] = min(starts[i], limit)
    return starts


def draw_label(out, label, x, top, anchor, dot, elbow_x, k):
    """A label: title and text, its leader from the dot on the target -- through an elbow level with the title where one
    is given (a side label) -- to the text."""
    baseline = top + TITLE_PX * LABEL_ASCENT_EM * k
    mid = baseline - TITLE_PX * TITLE_MIDDLE_EM * k
    end_x = x - LEADER_TO_TEXT_PX * k if anchor == 'start' else x + LEADER_TO_TEXT_PX * k
    points = [dot] + ([(elbow_x, mid)] if elbow_x is not None else []) + [(end_x, mid)]
    out.append('<path d="%s" class="lead"/>' % path_of(points))
    out.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (num(dot[0]), num(dot[1]), num(DOT_RADIUS_PX * k), INK))
    out.append('<text x="%s" y="%s" class="h" text-anchor="%s">%s</text>' % (num(x), num(baseline), anchor, esc(label['title'])))
    y = baseline + TITLE_TO_TEXT_PX * k
    for line in label.get('text', []):
        out.append('<text x="%s" y="%s" class="s" text-anchor="%s">%s</text>' % (num(x), num(y), anchor, esc(line)))
        y += TEXT_LINE_PX * k


# -- the figure -----------------------------------------------------------------------------------------------------------------

def figure(spec_path, eyes):
    spec = read_spec(spec_path)
    folder = os.path.dirname(os.path.abspath(spec_path))
    net = eyes.network.read_network(os.path.join(folder, spec['network']))
    area = area_of(spec, net, eyes)
    width = float(spec.get('width', REFERENCE_WIDTH_PX))
    k = width / REFERENCE_WIDTH_PX
    labels = spec.get('labels', [])
    side_of = {s: [lb for lb in labels if lb['side'] == s] for s in SIDES}
    gutter = {s: (max([text_width(lb, k) for lb in side_of[s]]) + GUTTER_GAP_PX * k if side_of[s] else 0.0)
              for s in ('left', 'right')}
    gutter.update({s: (max([label_height(lb, k) for lb in side_of[s]]) + GUTTER_GAP_PX * k if side_of[s] else 0.0)
                   for s in ('top', 'bottom')})
    pad = CARD_PAD_PX * k
    map_w = width - 2 * pad - gutter['left'] - gutter['right']
    w, s, e, n = area
    if not (e > w and n > s):
        raise Refused('the frame %s encloses nothing' % ', '.join(num(v) for v in area))
    if map_w <= 0:
        raise Refused('the labels at the sides leave no room for the map: fewer or shorter labels at left and right')
    scale = map_w / (e - w)
    map_h = (n - s) * scale
    origin = (pad + gutter['left'], pad + gutter['top'])
    # The eyes sample their lines to a quarter of the frame's pixel: the frame is the canvas's own.
    frame = eyes.frame.Frame(w, n, max(1, int(round(map_w))), max(1, int(math.ceil(map_h))), 1.0 / scale)
    source = eyes.features.Source(net, eyes.spec.specification(), frame)
    highlight = None
    if spec.get('highlight'):
        highlight = eyes.selection.Highlight(spec['highlight'], source)
        refusals = highlight.resolve()
        if refusals:
            raise Refused('highlight: %s' % refusals[0].words)
    fig = Figure(area, k, origin, scale, highlight)
    inside = inside_roads(net)
    ctx = argparse.Namespace(eyes=eyes, inside=inside, inside_addresses={source.book.road(r) for r in inside},
                             metres=lambda px: px * k / scale)
    for layer in LAYERS:
        if layer in spec.get('draw', []):
            try:
                DRAW[layer](fig, source, ctx)
            except eyes.InWords as r:
                # A block only the editor writes (the eyes' `missing-block`) is had by writing the level from the editor.
                hint = ' -- write the level from the editor' if getattr(r, 'code', None) == 'missing-block' else ''
                raise Refused('%s cannot be drawn from %s: %s%s' % (layer, spec['network'], r.words, hint))
    if 'axes' in spec:
        draw_axes(fig, source, spec['axes'], eyes)
    if 'generate' in spec:
        draw_generate(fig, source, spec['generate'], eyes)

    # Labels: each side's in the order of their targets, so no two leaders cross.
    out = []
    height = origin[1] + map_h + gutter['bottom'] + pad
    for side in SIDES:
        placed = []
        for lb in side_of[side]:
            where = 'label %r' % lb['title']
            dot = fig.px(target_point(lb['target'], source, eyes, where))
            if not (origin[0] <= dot[0] <= origin[0] + map_w and origin[1] <= dot[1] <= origin[1] + map_h):
                raise Refused('%s: its target lies outside the frame' % where)
            placed.append((dot, lb))
        if not placed:
            continue
        across = 1 if side in ('left', 'right') else 0
        placed.sort(key=lambda t: (t[0][across], t[1]['title']))
        if across:
            sizes = [label_height(lb, k) for _, lb in placed]
            # A side label's title stands level with its target where the others let it.
            wanted = [p[1] - TITLE_PX * (LABEL_ASCENT_EM - TITLE_MIDDLE_EM) * k for p, _ in placed]
            starts = spread(wanted, sizes, pad, height - pad, LABEL_GAP_PX * k)
            if starts[0] < pad:
                raise Refused('the labels at the %s are taller than the figure: move one to another side' % side)
            stub = (LEADER_STUB_PX + LEADER_TO_TEXT_PX) * k
            for (dot, lb), top in zip(placed, starts):
                if side == 'right':
                    x = origin[0] + map_w + GUTTER_GAP_PX * k
                    draw_label(out, lb, x, top, 'start', dot, x - stub, k)
                else:
                    x = origin[0] - GUTTER_GAP_PX * k
                    draw_label(out, lb, x, top, 'end', dot, x + stub, k)
        else:
            sizes = [text_width(lb, k) + LEADER_TO_TEXT_PX * k for _, lb in placed]
            starts = spread([p[0] + LEADER_SLANT_PX * k for p, _ in placed], sizes, pad, width - pad, LABEL_GAP_PX * k)
            if starts[0] < pad:
                raise Refused('the labels at the %s are wider than the figure: move one to another side' % side)
            for (dot, lb), left in zip(placed, starts):
                top = (pad if side == 'top' else origin[1] + map_h + GUTTER_GAP_PX * k)
                draw_label(out, lb, left + LEADER_TO_TEXT_PX * k, top, 'start', dot, None, k)

    style = ('.lead{stroke:%s;stroke-width:%s;fill:none}.h{fill:%s;font-weight:600;font-size:%spx}'
             '.s{fill:%s;font-size:%spx}.n{fill:%s;font-weight:600;font-size:%spx}'
             % (INK, num(LEADER_WIDTH_PX * k), INK, num(TITLE_PX * k), INK_SECONDARY, num(TEXT_PX * k), INK,
                num(LANE_NUMBER_PX * k)))
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" width="%s" height="%s" font-family="%s">'
             % (num(width), num(height), num(width), num(height), FONT_FAMILY),
             '<defs><style>%s</style><clipPath id="map"><rect x="%s" y="%s" width="%s" height="%s"/></clipPath></defs>'
             % (style, num(origin[0]), num(origin[1]), num(map_w), num(map_h)),
             '<rect width="100%%" height="100%%" fill="%s"/>' % WHITE,
             '<g clip-path="url(#map)">'] + fig.out + ['</g>'] + out + ['</svg>']
    return '\n'.join(lines) + '\n'


def out_of(spec_path):
    """The SVG a spec writes: its `out`, relative to the spec, else <name>.svg beside it."""
    given = read_spec(spec_path).get('out')
    if given:
        return os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(spec_path)), given))
    if not spec_path.endswith(SPEC_SUFFIX):
        raise Refused('the spec is named <name>%s, or names its `out`, or --out names the SVG' % SPEC_SUFFIX)
    return spec_path[:-len(SPEC_SUFFIX)] + '.svg'


def main(argv=None):
    parser = argparse.ArgumentParser(description='A model figure of the docs: an MR Network document as an SVG.')
    parser.add_argument('spec', help='<name>.figure.json')
    parser.add_argument('--plugin', default=os.environ.get('METAROAD_PLUGIN'), help='the MetaRoad plugin folder')
    parser.add_argument('--out', help="the SVG to write (default: the spec's `out`, else <name>.svg beside the spec)")
    args = parser.parse_args(argv)
    try:
        out = args.out or out_of(args.spec)
        eyes = eyes_from(args.plugin)
        try:
            svg = figure(args.spec, eyes)
        except eyes.InWords as r:       # the eyes' refusals: a document or an address they cannot read, in one line
            raise Refused(r.words)
    except Refused as r:
        print('model_figure refused: %s' % r, file=sys.stderr)
        return 1
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(svg)
    print('model_figure wrote %s' % out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
