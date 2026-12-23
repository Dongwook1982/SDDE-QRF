#!/usr/bin/env python3
"""
Count the entity instances of an IFC (STEP) file by class.

The file is read as a stream, so multi-gigabyte models do not have to be loaded
into memory. The total covers every instance in the DATA section (geometry,
property sets, relationships, ...). Physical members are listed separately,
because the two numbers differ by orders of magnitude.

Usage: python scripts/count_ifc_entities.py model.ifc [--csv counts.csv]
"""
import argparse
import csv
import re
from collections import Counter

PHYSICAL = ["IfcBeam", "IfcColumn", "IfcSlab", "IfcBearing", "IfcFooting", "IfcPile", "IfcWall",
            "IfcMember", "IfcPlate", "IfcRailing", "IfcCovering", "IfcTendon", "IfcReinforcingBar",
            "IfcBuildingElementProxy"]
# Quoted strings are matched first, so text that looks like an instance is skipped.
TOKEN = re.compile(rb"'(?:[^']|'')*'|#\d+\s*=\s*(\(|[A-Za-z][A-Za-z0-9_]*)")


def count(path):
    """Return a Counter {upper-case class name: instances}."""
    out, buf = Counter(), b""
    with open(path, "rb") as fh:
        for line in fh:
            buf += line
            # Go on reading while a statement or a quoted string is still open
            if not line.rstrip().endswith(b";") or buf.count(b"'") % 2:
                continue
            for m in TOKEN.finditer(buf):
                if m.group(1):
                    name = m.group(1).decode().upper()
                    out["COMPLEX_INSTANCE" if name == "(" else name] += 1
            buf = b""
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ifc")
    ap.add_argument("--csv", help="write the count of every class to this file")
    args = ap.parse_args()
    c = count(args.ifc)
    print(f"All entity instances: {sum(c.values()):,} in {len(c)} classes")
    print("Physical members (exact class, type objects excluded):")
    for name in PHYSICAL:
        print(f"  {name:26s}{c[name.upper()]:>10,}")
    print(f"  {'Total':26s}{sum(c[n.upper()] for n in PHYSICAL):>10,}")
    print("Ten most frequent classes:")
    for name, n in c.most_common(10):
        print(f"  {name:40s}{n:>10,}")
    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["ifc_class", "instances"])
            w.writerows(c.most_common())


if __name__ == "__main__":
    main()
