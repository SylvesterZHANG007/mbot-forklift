# SPDX-FileCopyrightText: 2026 SylvesterZHANG007
# SPDX-License-Identifier: MIT
"""Estimate F125H clearance for a seated block at 110 mm insertion. Units are mm."""

import argparse
import math


def gaps(stroke=130.0, loss=0.0):
    """Return gaps at the mast and tip sides for the nominal pallet geometry."""
    if not (math.isfinite(stroke) and math.isfinite(loss) and stroke >= 0 and loss >= 0):
        raise ValueError("Stroke and loss must be finite and nonnegative.")
    angle = math.atan(1 / 60)
    contact_near = 6.47089026946 + 3 + 15 / 60 + stroke
    near = contact_near - 17.5 * math.cos(angle) - 120 - loss
    return near, near + 100 * math.sin(angle)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stroke", type=float, default=130, help="Vertical rack travel in mm")
    parser.add_argument("--loss", type=float, default=0, help="Assumed vertical loss in mm")
    args = parser.parse_args()
    try:
        near, far = gaps(args.stroke, args.loss)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Nominal gap at mast side {near:.2f} mm")
    print(f"Nominal gap at tip side  {far:.2f} mm")
    if near <= 0:
        print("The nominal geometry has no positive stacking clearance.")
    if args.stroke > 130:
        print("This stroke exceeds the F125H design travel.")


if __name__ == "__main__":
    main()
