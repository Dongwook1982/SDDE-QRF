#!/usr/bin/env python3
"""
Data inconsistency audit (criteria a, b and c of the paper).

A record is counted as an inconsistency when
  (a) a required attribute is absent (buildingSMART IDM requirement list);
  (b) a value conflicts with the corresponding value in the reference source:
        geometric dimension   |x - x_ref| > 0.1 m
        other numeric value   |x - x_ref| / |x_ref| > 5 %
        text or code value    not equal after trimming and case folding
  (c) a coordinate differs from the reference position by more than 0.1 m.

RELEASE NOTE: this file was added in v1.1.0. The v1.0.0 archive did not contain
an audit script. This is a reference implementation of the published criteria.
The project data behind the counts 405 and 217 are not public, so the example
shipped here is synthetic and does not reproduce those counts.

Input CSV columns
  entity_id    identifier shared by the joined sources (for example IFC GlobalId)
  source_type  category used for reporting: BIM, GIS, IOT or FM
  attribute    attribute name
  kind         required | length_m | numeric | text | coordinate_m
  value        value in this source (coordinates as "x;y" or "x;y;z", in m)
  reference    corresponding value in the reference source (blank for "required")

Usage
  python scripts/audit_inconsistencies.py examples/audit/before.csv --after examples/audit/after.csv
"""
import argparse
import csv
import math
import sys
from collections import Counter

GEOMETRY_TOL_M = 0.1
NUMERIC_TOL = 0.05
COORD_TOL_M = 0.1
EPS = 1e-9   # keeps a difference equal to the tolerance from failing by round-off


def classify(row, geometry_tol=GEOMETRY_TOL_M, numeric_tol=NUMERIC_TOL, coord_tol=COORD_TOL_M):
    """Return 'a', 'b' or 'c' for an inconsistency, or None if consistent."""
    kind, value, ref = row["kind"].strip(), row["value"].strip(), row["reference"].strip()
    if kind == "required":
        return None if value else "a"
    if not value or not ref:
        return None   # nothing to compare; absence is audited by 'required' rows
    if kind == "coordinate_m":
        p, q = ([float(v) for v in t.split(";")] for t in (value, ref))
        return "c" if math.dist(p, q) > coord_tol + EPS else None
    if kind == "length_m":
        return "b" if abs(float(value) - float(ref)) > geometry_tol + EPS else None
    if kind == "numeric":
        x, r = float(value), float(ref)
        if r == 0:
            return "b" if x != 0 else None
        return "b" if abs(x - r) / abs(r) > numeric_tol + EPS else None
    if kind == "text":
        return "b" if value.casefold() != ref.casefold() else None
    raise ValueError(f"unknown kind: {kind!r}")


def audit(path, **tol):
    by_source, by_rule = Counter(), Counter()
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            by_source[row["source_type"]] += 0
            rule = classify(row, **tol)
            if rule:
                by_source[row["source_type"]] += 1
                by_rule[rule] += 1
    return by_source, by_rule


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit data inconsistencies")
    ap.add_argument("before")
    ap.add_argument("--after")
    ap.add_argument("--geometry-tol", type=float, default=GEOMETRY_TOL_M, help="m")
    ap.add_argument("--numeric-tol", type=float, default=NUMERIC_TOL, help="fraction, 0.05 = 5%%")
    ap.add_argument("--coord-tol", type=float, default=COORD_TOL_M, help="m")
    args = ap.parse_args()
    tol = dict(geometry_tol=args.geometry_tol, numeric_tol=args.numeric_tol, coord_tol=args.coord_tol)
    src, rule = audit(args.before, **tol)
    print("before:", sum(src.values()), dict(src), "| by criterion:", dict(rule))
    if args.after:
        src2, rule2 = audit(args.after, **tol)
        print("after: ", sum(src2.values()), dict(src2), "| by criterion:", dict(rule2))
        if sum(src.values()):
            print(f"reduction: {100 * (1 - sum(src2.values()) / sum(src.values())):.1f}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
