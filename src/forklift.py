# SPDX-FileCopyrightText: 2026 SylvesterZHANG007
# SPDX-License-Identifier: MIT
# The physical hardware design is released under CERN-OHL-P-2.0.

"""F125H printable hardware. All dimensions are in mm.

X points forward from the upper deck edge, Y up from the floor and Z
towards side A (the display). The skid is built separately in its bed pose.
The extra decimals preserve alignment with the original chassis datums.
"""

from math import cos, pi, sin, sqrt

from geometry import (
    box, chamfer_tool, clean, cut, cylinder, fillet, intersect, join, prism, transform,
)

A, B = 1, -1
TOP_DECK = 139.728016576648
MID_DECK = 74.05250004946
UPPER_EAR_TOP = TOP_DECK - 3.175 - 0.18
EAR_X = -5.01424819167
HOLE_OFFSET = -0.009848869
EAR_BORE = 3.4
MAST_FACE = 17.0
WEB_BACK = MAST_FACE - 12.7
SHAFT_X = -10.8
SHAFT_Y = 163.294387191007
SHAFT_Z = 64.0
REAR_WALL = SHAFT_Z - 26
BED_FACE = REAR_WALL - 2.3
OUTPUT_WALL = SHAFT_Z - 3
FLANGE = OUTPUT_WALL + 2.25
BEAM_X = 24.25
TINE_Y = 6.47089026946
TINE_LENGTH = 125.0
ROOT_THICKNESS = 3.0
RAMP_RISE = 2.0
TIP_LENGTH = 5.0
TIP_RISE = 3.0

# Small offsets between sides come from the existing rack interfaces.
GUIDE_X = {A: 9.119391126245, B: 9.125}
RACK_HOLE_X = {A: 9.977965283055, B: 9.983574156945}


def side_box(side, x, y, z, x1, y1, z1):
    lo, hi = sorted((side * z, side * z1))
    return box(x, y, lo, x1, y1, hi)


def bore(side, x, y, z, radius, length):
    return cylinder(x, y, side * z, radius, length, (0, 0, side))


def guide(side):
    """C-channel around the rack, open on its outboard side."""
    x = GUIDE_X[side]
    channel = side_box(side, x - 7.725, 10.5, 65, MAST_FACE, 178.5, 76.1)
    channel = cut(channel, side_box(side, x - 6.025, 9.5, 66.6, x + 6.025, 179.5, 74.4))
    channel = cut(channel, side_box(side, x - 2.508, 9.5, 74.1, x + 4.225, 179.5, 77.1))
    return cut(channel, bore(side, SHAFT_X, SHAFT_Y, SHAFT_Z, 17.85, 14))


def wing(side):
    """Each rail carries two coaxial mounting ears and two triangular braces."""
    web = side_box(side, WEB_BACK, MID_DECK, 55.5, MAST_FACE, UPPER_EAR_TOP, 65.25)
    part = join(guide(side), web)
    x = EAR_X
    z = HOLE_OFFSET + 49.5 * side
    for y in (MID_DECK, UPPER_EAR_TOP - 5):
        ear = join(
            cylinder(x, y, z, 4.25, 5),
            box(x, y, z - 4.25, MAST_FACE, y + 5, z + 4.25),
            side_box(side, WEB_BACK, y, abs(z), MAST_FACE, y + 5, 59),
        )
        ear = cut(ear, cylinder(x, y - 1, z, EAR_BORE / 2, 7))
        part = join(part, ear)
    for y, sign in ((MID_DECK, 1), (UPPER_EAR_TOP, -1)):
        outline = [(4.8, 46.5), (4.8, 56), (15, 56)]
        brace = prism([(WEB_BACK, y + sign * d, side * t) for d, t in outline],
                      (MAST_FACE - WEB_BACK, 0, 0))
        part = join(part, brace)
    return clean(part)


def mast():
    crossbar = box(MAST_FACE - 8, 111, -58, MAST_FACE, 123, 58)
    part = join(wing(B), crossbar, wing(A))
    part = fillet(part, 5, lambda q: (
        q[3] - q[0] > 7.9 and abs(abs(q[2]) - 55.5) < 0.001
        and min(abs(q[1] - 111), abs(q[1] - 123)) < 0.001
        and q[4] - q[1] < 0.001
    ))
    return clean(part)


def bracket(side):
    """Slide the servo in from above. The four-hole back sits on the print bed."""
    def block(*coords):
        return side_box(side, *coords)

    x, y = SHAFT_X, SHAFT_Y
    left, right = x - 28, x + 13
    bed, wall, deck = BED_FACE, REAR_WALL, TOP_DECK
    part = block(left, deck, bed, right, y + 13.5, wall)
    part = fillet(part, 1.5, lambda q: (
        abs(q[1] - y - 13.5) < 0.001 and q[4] - q[1] < 0.001 and q[5] - q[2] > 2.2
    ))
    cable = block(x - 18.3, y - 10.2, bed - 1, x + 3.2, y + 9.9, wall + 1)
    cable = fillet(cable, 1.65, lambda q: q[5] - q[2] > 4)
    part = cut(part, cable)
    part = join(
        part,
        block(-60, deck, bed, -0.65, deck + 4, FLANGE),
        block(left, y - 13.5, bed, right, y - 10.5, FLANGE),
        block(-37.7, deck + 3, bed, -0.65, y - 10.5, FLANGE),
    )

    # Tapered cheeks, two lower tabs and a 30 x 16 mounting pattern.
    profile = [(wall - 0.3, y - 11), (FLANGE, y - 11), (FLANGE, y - 5.7),
               (wall + 4.6, y + 13.5), (wall - 0.3, y + 13.5)]
    for u in (left, right - 3):
        part = join(part, prism([(u, v, side * z) for z, v in profile], (3, 0, 0)))
    face = OUTPUT_WALL
    for u in (x - 22.5, x + 7.5):
        part = join(
            part,
            bore(side, u, y - 8, face + 0.2, 2.65, FLANGE - face - 0.2),
            block(u - 2.65, y - 11, face + 0.2, u + 2.65, y - 8, FLANGE),
        )
        part = cut(part, bore(side, u, y - 8, face - 0.1, 0.8, 3))
        part = cut(part, bore(side, u, y - 8, face + 1.1, 1.9, 1.6))
        for v in (y - 8, y + 8):
            part = cut(part, bore(side, u, v, bed - 0.1, 0.8, 2.55))
            part = cut(part, bore(side, u, v, bed - 0.1, 1.875, 1.25))

    # Two ribs transfer load to the rear foot. Clear the display screw and knob.
    for z in (bed, 49.2):
        lo = min(z * side, (z + 3) * side)
        rib = [(-51, deck + 3.5, lo), (-36.8, deck + 3.5, lo), (-36.8, y - 10.55, lo)]
        part = join(part, prism(rib, (0, 0, 3)))
    part = cut(part, block(EAR_X - 34, deck - 1, 55.8, EAR_X - 26, deck + 4.9, 65))
    part = cut(part, block(-11.9, deck - 1, 53.95, 4, deck + 8.3, 66))

    # The front fastener shares the mast ear. The rear lands 50 mm behind it.
    z = HOLE_OFFSET + 49.5 * side
    part = cut(part, cylinder(EAR_X, deck - 1, z, EAR_BORE / 2, 17))
    radius = 5.85 / sqrt(3)
    trap = [(EAR_X + radius * cos(i * pi / 3), deck + 8.5,
             z + radius * sin(i * pi / 3)) for i in range(6)]
    part = cut(part, prism(trap, (0, 7, 0)))
    part = cut(part, cylinder(EAR_X - 50, deck - 1, HOLE_OFFSET + 60 * side, 1.7, 8))
    return clean(part)


def tines():
    """Intersect the ramp and tip profile with each taper in plan view."""
    length = TINE_LENGTH
    end = length - TIP_LENGTH
    height = ROOT_THICKNESS + RAMP_RISE
    peak = height + TIP_RISE
    ramp = [(0, 0), (length, 0), (length, height), (length - 3, peak),
            (end + 0.55, peak), (end + 0.4, height + 0.4), (end, height),
            (0, ROOT_THICKNESS)]
    stock = prism([(BEAM_X + x, TINE_Y + y, -40) for x, y in ramp], (0, 0, 80))

    def at(q, x, y):
        return (q[5] - q[2] > 78 and abs(q[0] - BEAM_X - x) < 0.001
                and abs(q[1] - TINE_Y - y) < 0.001)

    stock = fillet(stock, 0.55, lambda q: at(q, length - 3, peak) or at(q, end + 0.55, peak))
    stock = fillet(stock, 0.40, lambda q: at(q, end + 0.4, height + 0.4))
    outline = [(0, 33.32), (length, 23.7), (length, 16.4), (0, 11.92)]
    for side in (B, A):
        points = [(BEAM_X + x, TINE_Y - 1, side * z) for x, z in outline]
        blank = prism(points, (0, peak + 2, 0))
        blank = fillet(blank, 1.55, lambda q: (
            abs(q[0] - BEAM_X - length) < 0.001 and q[4] - q[1] > peak + 1
        ))
        yield intersect(blank, stock)


def fork():
    x = BEAM_X
    part = box(x - 5, 3, -81, x, 21, 81)
    for side in (B, A):
        u = RACK_HOLE_X[side]
        end = join(
            side_box(side, u - 2.7, 10.5, 74, u + 2.7, 24.5, 81),
            side_box(side, u - 2.7, 10.5, 76.85, x, 24.5, 81),
            side_box(side, x - 5, 20, 73, x, 24.5, 81),
        )
        for y in (15.5, 20.5):
            end = cut(end, bore(side, u, y, 72, 1.08, 11))
        part = join(part, end)
    part = join(part, *tines())
    part = fillet(part, 1.5, lambda q: (
        abs(q[0] - x) < 0.001 and abs(q[3] - x) < 0.001
        and abs(q[5] - q[2] - 21.4) < 0.001
        and min(abs(q[1] - TINE_Y), abs(q[1] - TINE_Y - ROOT_THICKNESS)) < 0.001
    ))
    return clean(part)


def skid():
    """The outer screws clamp the feet. The inner screws adjust floor clearance."""
    part = box(-7, 11.5, -47, 7, 20.8, 47)
    for z in (-40, 40):
        pad = box(-7, 0, z - 7, 7, 13, z + 7)
        pad = fillet(pad, 6.5, lambda q: abs(q[1]) < 0.0001 and q[5] - q[2] > 13.9)
        part = join(part, pad)
    part = fillet(part, 4, lambda q: (
        abs(q[1] - 11.5) < 0.0001 and q[3] - q[0] > 13.99 and abs(abs(q[2]) - 33) < 0.0001
    ))
    part = fillet(part, 1.2, lambda q: (
        abs(q[1]) < 0.0001 and abs(q[4]) < 0.0001 and abs(q[3] - q[0] - 1) < 0.0001
    ))
    for z in (-40, 40):
        part = cut(part, cylinder(0, 6.8, z, 1.35, 15))
        part = cut(part, chamfer_tool(20.35, z, 1))
    for z in (-28, 28):
        part = cut(part, cylinder(0, 10.5, z, 1.35, 11))
        part = cut(part, chamfer_tool(11.95, z, -1))
    # Map the deck mating face to Z = 0. The rounded feet print upwards.
    return transform(clean(part), 0, 0, 1, 47, -1, 0, 0, 7, 0, -1, 0, 20.8)
