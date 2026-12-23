#!/usr/bin/env python3
"""
Apply a planar offset or affine correction to IFC footprint WKT literals.

Added in v1.1.0. The paper reports a 0.8 m systematic offset between the IFC
project base point and the CityGML origin. The project-specific components of
that offset are not published, so they have no default here and must be given.

Usage
  python scripts/apply_crs_offset.py "POLYGON((0 0, 1 0, 1 1, 0 0))" --dx 0.5 --dy 0.6
  python scripts/apply_crs_offset.py "POINT(10 20)" --matrix 1 0 0 1 0.5 0.6
"""
import argparse
import re

NUM = r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?"
PAIR = re.compile(rf"({NUM})\s+({NUM})")


def transform_wkt(wkt, a, b, d, e, dx, dy, ndigits=6):
    """x' = a*x + b*y + dx,  y' = d*x + e*y + dy (2D coordinates, EPSG:5179 metres)."""
    def fmt(v):
        return f"{v:.{ndigits}f}".rstrip("0").rstrip(".")

    def repl(m):
        x, y = float(m.group(1)), float(m.group(2))
        return f"{fmt(a * x + b * y + dx)} {fmt(d * x + e * y + dy)}"
    return PAIR.sub(repl, wkt)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Correct IFC footprint WKT")
    ap.add_argument("wkt")
    ap.add_argument("--dx", type=float)
    ap.add_argument("--dy", type=float)
    ap.add_argument("--matrix", type=float, nargs=6, metavar=("A", "B", "D", "E", "DX", "DY"))
    args = ap.parse_args()
    if args.matrix:
        m = args.matrix
    elif args.dx is not None and args.dy is not None:
        m = [1, 0, 0, 1, args.dx, args.dy]
    else:
        ap.error("give --dx and --dy, or --matrix")
    print(transform_wkt(args.wkt, *m))
