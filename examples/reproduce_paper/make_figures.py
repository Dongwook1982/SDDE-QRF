#!/usr/bin/env python3
"""
Draw Figs. 1-11 of the paper.

Figs. 7-10 plot the published counts, stage times and fitted parameters held in
published_values.py. Usage: python make_figures.py [output_dir] [--dpi 600]
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle

import published_values as pv

INK, NAVY, MID, GRID, LIGHT = "#1a1a1a", "#16305c", "#8f959c", "#d9dce0", "#eef0f3"
plt.rcParams.update({
    "font.family": "sans-serif", "font.cursive": ["DejaVu Sans"], "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"], "font.size": 9,
    "axes.edgecolor": "#555555", "axes.linewidth": 0.8, "axes.labelcolor": INK, "text.color": INK,
    "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "mathtext.fontset": "custom", "mathtext.rm": "Liberation Sans",
    "mathtext.it": "Liberation Sans:italic", "mathtext.bf": "Liberation Sans:bold", "pdf.fonttype": 42})


def canvas(w, h):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text="", fc="white", ec=NAVY, color=INK, size=9, weight="normal", lw=0.9, **kw):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size, color=color, weight=weight, **kw)


def arrow(ax, p, q):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=11, lw=1.2, color=NAVY, shrinkA=0, shrinkB=0))


def layers(rows, note=None, link=None):
    """Stack of labelled tiers, each with four cells."""
    H = len(rows) * 1.12 - 0.27 + (0.5 if note else 0.1)
    fig, ax = canvas(7, H)
    y = H - 0.05
    for i, (tag, title, cells) in enumerate(rows):
        y -= 0.85
        box(ax, 0.05, y, 0.8, 0.85, tag, fc=NAVY, color="white", weight="bold", size=9.5)
        box(ax, 0.85, y, 6.1, 0.85)
        ax.text(3.9, y + 0.68, title, ha="center", va="center", weight="bold", fontsize=10)
        ax.plot([1.0, 6.8], [y + 0.53, y + 0.53], color=MID, lw=0.6)
        for j, c in enumerate(cells):
            ax.text(0.85 + 6.1 * (j + 0.5) / len(cells), y + 0.26, c, ha="center", va="center", fontsize=8.5, linespacing=1.15)
            if j:
                ax.plot([0.85 + 6.1 * j / len(cells)] * 2, [y + 0.07, y + 0.46], color=GRID, lw=0.8)
        if i < len(rows) - 1:
            up = link[1] if link else False
            a, b = (3.9, y - 0.02), (3.9, y - 0.25)
            arrow(ax, *((b, a) if up else (a, b)))
            if link:
                ax.text(4.05, y - 0.135, link[0][i], va="center", fontsize=8, style="italic", color="#444444")
            y -= 0.27
    if note:
        ax.text(0.05, 0.2, note, fontsize=8.5, va="center")
    return fig


def fig1():
    return layers([
        ("Layer 4", "Digital Twin and Decision Support", ["Real-time\nSHM monitoring", "Deterioration\nmodel", "Preliminary\nRUL estimate", "Maintenance\nalert"]),
        ("Layer 3", "Compliance Checking and Quality Validation", ["Automated\nrule checking", "Inconsistency\naudit", "False-negative\nanalysis", "QA/QC\nreporting"]),
        ("Layer 2", "Semantic Rule Base", ["Regulation\ntext parsing", "Ontology mapping\n(ifcOWL, GeoSPARQL)", "SHACL and SWRL\nrule encoding", "Rule\nverification"]),
        ("Layer 1", "Data Standardization", ["BIM\n(IFC 4.3)", "GIS (CityGML,\nshapefile)", "IoT sensor\nstreams", "FM\n(COBie)"])],
        link=(["alerts and state updates", "machine-readable rules", "standardized RDF graph"], True))


def fig2():
    return layers([
        ("Tier 1", "Data Ingestion", ["IfcOpenShell 0.7.0\n(IFC 4.3)", "geopandas 0.14\n(GIS, CityGML)", "Mosquitto 2.0\n(MQTT)", "Kafka 3.6, Flink 1.18\n(streaming)"]),
        ("Tier 2", "Semantic Reasoning and Validation", ["RDFLib 6.3", "Apache Jena 4.9", "Protégé 5.6", "PySHACL 0.23"]),
        ("Tier 3", "Storage, API, and Visualization", ["GraphDB 10\n(RDF store)", "FastAPI 0.109\n(REST API)", "Unity and Cesium\n(dashboard)"])],
        note="Runtime: Python 3.11, Ubuntu 22.04, Docker 24.0, Intel Core i9-13900K, 64 GB RAM",
        link=(["RDF triples", "validated facts and SHACL reports"], False))


def fig3():
    fig, ax = plt.subplots(figsize=(7, 2.7))
    names, v = list(pv.STAGES_MIN), list(pv.STAGES_MIN.values())
    total = sum(v)
    names, v, sd = names + ["End-to-end total"], v + [total], [0.3, None, 1.2, None]
    y = np.arange(len(v))[::-1]
    ax.barh(y, v, color=[NAVY] * 3 + [MID], height=0.58)
    for yi, x, s in zip(y, v, sd):
        if s:
            ax.errorbar(x, yi, xerr=s, color=INK, lw=1.1, capsize=3)
        ax.text(x + (s or 0) + 0.4, yi, f"{x:.1f} min" + (f" (σ = {s})" if s else ""), va="center", fontsize=9)
    ax.set_yticks(y, names)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, 28)
    ax.set_xlabel("Processing time (min)")
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def fig4():
    fig, ax = canvas(7, 3.75)
    steps = [("1", "Text\nparsing", "spaCy 3.7 NER\n(F1 = 0.86)"), ("2", "Ontology\nmapping", "IFC property to\nontology property"),
             ("3", "Rule\nformalization", "134 SHACL shapes\n22 SWRL rules"), ("4", "BIM schema\nintegration", "ifcOWL and\nRDF triple store"),
             ("5", "Rule\nexecution", "PySHACL 0.23\n(deterministic)")]
    for i, (n, t, d) in enumerate(steps):
        x = 0.05 + i * 1.41
        box(ax, x, 2.2, 1.2, 1.5)
        box(ax, x, 3.42, 1.2, 0.28, n, fc=NAVY, color="white", weight="bold")
        ax.text(x + 0.6, 3.1, t, ha="center", va="center", weight="bold", fontsize=9)
        ax.text(x + 0.6, 2.53, d, ha="center", va="center", fontsize=8.2)
        if i < 4:
            arrow(ax, (x + 1.21, 2.95), (x + 1.4, 2.95))
    ax.text(0.05, 1.93, "Example for one clause", weight="bold", fontsize=9)
    rows = [("Clause", "KDS 24 14 21 §5.3.2"), ("Mapping", "Pset_ColumnCommon.LoadCapacity → ex:loadCapacity"),
            ("Shape target", "sh:targetClass ifc:IfcColumn"), ("Constraint", "sh:path ex:loadCapacity ; sh:minInclusive 500 (kN)"),
            ("Output", "sh:Violation if the stored value is below 500 kN")]
    for i, (k, v) in enumerate(rows):
        y = 1.46 - i * 0.35
        box(ax, 0.05, y, 1.3, 0.35, k, fc=LIGHT, ec=MID, size=8.5, lw=0.6)
        ax.add_patch(Rectangle((1.35, y), 5.6, 0.35, fc="white", ec=MID, lw=0.6))
        ax.text(1.5, y + 0.175, v, va="center", fontsize=8.5, family="DejaVu Sans Mono" if i in (1, 2, 3) else None)
    return fig


def fig5():
    fig, ax = canvas(7, 5.0)
    for i, t in enumerate(["Accelerometer", "Strain gauge", "Crack meter", "SCADA PLC"]):
        box(ax, 0.05 + i * 1.33, 4.55, 1.23, 0.4, t, size=8.8, fc=LIGHT)
        arrow(ax, (0.665 + i * 1.33, 4.54), (0.665 + i * 1.33, 4.2))
    rows = [(3.65, "MQTT broker (Mosquitto 2.0)", "QoS-1, TLS 1.3; one reading per 100 ms", "12 ms"),
            (2.85, "Apache Kafka 3.6", "SASL/SCRAM-512; 72 h log retention", "50 ms"),
            (2.05, "Apache Flink 1.18", "per-event anomaly filter; 500 ms window for aggregation only", "115 ms"),
            (1.25, "Semantic alignment and dashboard", "sensor-to-IFC lookup; GraphDB 10; FastAPI (OAuth 2.0)", "225 ms")]
    ax.text(6.2, 4.38, "Cumulative\nmean latency", ha="center", va="center", fontsize=8.5, weight="bold")
    for i, (y, t, d, ms) in enumerate(rows):
        box(ax, 0.05, y, 5.22, 0.54)
        ax.text(2.66, y + 0.37, t, ha="center", va="center", weight="bold", fontsize=9.3)
        ax.text(2.66, y + 0.15, d, ha="center", va="center", fontsize=8.4)
        ax.text(6.2, y + 0.27, ms, ha="center", va="center", fontsize=10, weight="bold" if i == 3 else "normal")
        ax.plot([5.35, 5.75], [y + 0.27] * 2, color=MID, lw=0.8)
        if i < 3:
            arrow(ax, (2.66, y - 0.01), (2.66, y - 0.25))
    ax.add_patch(FancyArrowPatch((2.66, 1.24), (2.66, 0.88), arrowstyle="-|>", mutation_scale=11, lw=1.2, color=NAVY, ls="--", shrinkA=0, shrinkB=0))
    ax.text(2.78, 1.07, "anomaly events only (asynchronous)", fontsize=8.2, style="italic", va="center")
    ax.add_patch(Rectangle((0.05, 0.33), 5.22, 0.54, fc="white", ec=NAVY, lw=0.9, ls="--"))
    ax.text(2.66, 0.70, "Incremental SHACL re-validation and alert rule", ha="center", va="center", weight="bold", fontsize=9.3)
    ax.text(2.66, 0.48, "affected element and connected elements (mean 14.3)", ha="center", va="center", fontsize=8.4)
    ax.text(6.2, 0.6, "additional\n0.8 s mean", ha="center", va="center", fontsize=9)
    ax.plot([5.35, 5.6], [0.6] * 2, color=MID, lw=0.8)
    ax.text(0.05, 0.12, "Streaming latency: 225 ms mean (σ = 31 ms) over 72 h; it excludes SHACL re-validation.", fontsize=8.5, va="center")
    return fig


def two_flows(left, right, sl, sr, foot):
    n = len(left)
    H = 0.5 + n * 0.62 + 1.3 + 0.3
    fig, ax = canvas(7, H)
    for x, head, steps, summ, fc in ((0.05, "Conventional manual workflow\n(three PE-certified engineers)", left, sl, "#5b626b"),
                                     (3.6, "Proposed SDDE-QRF\n(PySHACL, 134 SHACL shapes)", right, sr, NAVY)):
        y = H - 0.5
        box(ax, x, y, 3.35, 0.45, head, fc=fc, ec=fc, color="white", weight="bold", size=9)
        for i, (a, b) in enumerate(steps):
            y -= 0.62
            box(ax, x, y, 0.33, 0.44, str(i + 1), fc=fc, ec=fc, color="white", weight="bold")
            ax.add_patch(Rectangle((x + 0.33, y), 3.02, 0.44, fc="white", ec=fc, lw=0.8))
            ax.text(x + 0.43, y + 0.22, a, va="center", fontsize=8.8, weight="bold")
            ax.text(x + 3.27, y + 0.22, b, va="center", ha="right", fontsize=8.4)
            arrow(ax, (x + 1.67, y - 0.01), (x + 1.67, y - 0.175))
        y -= 1.24
        ax.add_patch(Rectangle((x, y), 3.35, 1.06, fc=LIGHT, ec=fc, lw=0.9))
        for i, s in enumerate(summ):
            ax.text(x + 1.67, y + 0.89 - i * 0.24, s, ha="center", va="center", fontsize=8.8, weight="bold" if i in (0, 3) else "normal")
    ax.text(3.5, 0.15, foot, ha="center", va="center", fontsize=8.6)
    return fig


def fig6():
    return two_flows(
        [("Model export and transfer", "manual"), ("Clause review", "KDS, AASHTO LRFD"), ("Compliance check", "visual inspection"),
         ("Result compilation", "manual report"), ("Quality review", "supervisor")],
        [("IFC ingestion to RDF", "4.7 min"), ("Rule loading", "0.3 min"), ("SHACL validation", "18.4 min"),
         ("Report generation", "JSON-LD, automatic"), ("Digital twin update", "GraphDB")],
        ["Total time: 46.1 min (σ = 3.8 min)", "n = 3 engineers", "Detected: 72 of 116 (mean)", "FN rate: 37.9%"],
        ["Total time: 23.4 min (sum of stages 1–3)", "n = 10 timing runs", "Detected: 95 of 116", "FN rate: 18.1%"],
        "Ground truth: 116 violations, four-reviewer consensus. Descriptive single-case comparison.")


def fig8():
    """Category-level detection; the workflow itself is in Fig. 6."""
    fig, ax = plt.subplots(figsize=(7, 3.4))
    names = list(pv.DETECTION)
    x = np.arange(len(names))
    gt = np.array([pv.DETECTION[n][0] for n in names])
    fa = gt - np.array([pv.DETECTION[n][1] for n in names])
    fm = gt - np.array([pv.DETECTION[n][2] for n in names])
    for off, v, c, lab in ((-0.19, fm, MID, "Conventional (mean of three engineers): 44 of 116 missed, FN rate 37.9%"),
                           (0.19, fa, NAVY, "Proposed SDDE-QRF: 21 of 116 missed, FN rate 18.1%")):
        ax.bar(x + off, 100 * v / gt, 0.35, color=c, label=lab)
        for i in range(len(x)):
            ax.text(x[i] + off, 100 * v[i] / gt[i] + 1.5, f"{100 * v[i] / gt[i]:.1f}", ha="center", fontsize=8.5)
    ax.set_xticks(x, [f"{n}\n(n = {g})" for n, g in zip(names, gt)], fontsize=8.5)
    ax.set_ylabel("False-negative rate (%)")
    ax.set_ylim(0, 119)
    ax.set_yticks(range(0, 101, 20))
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="upper left", fontsize=8.5, borderaxespad=0.1)
    fig.tight_layout()
    return fig


def fig7():
    fig, ax = plt.subplots(figsize=(7, 3.3))
    names = ["BIM models\n(IFC 4.3)", "GIS/geospatial\n(CityGML)", "IoT/sensor\nmetadata", "FM/COBie\nhandover"]
    v = list(pv.INCONSISTENCIES.values())
    x = np.arange(4)
    for off, k, c, lab in ((-0.19, 0, MID, "Before standardization (total 405)"), (0.19, 1, NAVY, "After standardization (total 217)")):
        ax.bar(x + off, [t[k] for t in v], 0.35, color=c, label=lab)
        for i, t in enumerate(v):
            s = f"{t[k]}" if k == 0 else f"{t[k]}\n(−{pv.pct_drop(*t):.1f}%)"
            ax.text(x[i] + off, t[k] + 2, s, ha="center", va="bottom", fontsize=8.8, linespacing=1.1)
    ax.set_xticks(x, names)
    ax.set_ylabel("Number of inconsistencies")
    ax.set_ylim(0, 150)
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="upper right", fontsize=8.8, ncols=2, borderaxespad=0.1)
    fig.tight_layout()
    return fig


STYLE = {"Bridge deck": (NAVY, "-", "o"), "Girders": ("#5b7bb0", "--", "s"), "Columns": (MID, "-.", "^")}


def fig9():
    fig, ax = plt.subplots(figsize=(7, 3.7))
    t = np.linspace(0, 32, 400)
    ax.axhline(70, color=INK, lw=0.8, ls=":")
    ax.text(0.3, 71, "70% maintenance threshold", fontsize=8.5, va="bottom")
    for n, (k, t0, conv) in pv.LOGISTIC.items():
        c, ls, m = STYLE[n]
        r = pv.rul(k, t0)
        ax.plot(t, 100 / (1 + np.exp(k * (t - t0))), color=c, ls=ls, lw=2, label=f"{n}: model, {r:.1f} years")
        ax.plot(r, 70, m, color=c, ms=7, zorder=4)
        ax.plot(conv, 66.3, m, mfc="white", mec=c, mew=1.4, ms=7, zorder=4, label=f"{n}: conventional, {conv} years")
    ax.set_xlim(0, 32)
    ax.set_ylim(40, 102)
    ax.set_xlabel("Years from present inspection")
    ax.set_ylabel("Condition index (%)")
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="upper right", fontsize=8.3, handlelength=2.8)
    fig.tight_layout()
    return fig


def fig10():
    fig, ax = plt.subplots(figsize=(7, 3.7))
    t = np.linspace(0, 30, 400)
    k, t0, _ = pv.LOGISTIC["Bridge deck"]
    f = lambda kk, tt: 100 / (1 + np.exp(kk * (t - tt)))
    ax.fill_between(t, f(k, t0 - 2), f(k, t0 + 2), color="#e3e6ea", lw=0, label="Nominal $k$ with $t_0$ ± 2 years")
    for m, c, ls in ((0.8, NAVY, ":"), (0.9, NAVY, "--"), (1.0, INK, "-"), (1.1, MID, "--"), (1.2, MID, ":")):
        r = pv.rul(k * m, t0)
        lab = "Nominal" if m == 1 else f"$k$ {'+' if m > 1 else '−'} {abs(m - 1) * 100:.0f}%"
        ax.plot(t, f(k * m, t0), color=c, ls=ls, lw=2.2 if m == 1 else 1.6, label=f"{lab} ({k * m:.3f}): {r:.1f} years to 70%")
    ax.axhline(70, color=INK, lw=0.8, ls=(0, (1, 2)))
    ax.text(0.3, 69, "70% maintenance threshold", fontsize=8.5, va="top")
    ax.set_xlim(0, 30)
    ax.set_ylim(40, 102)
    ax.set_xlabel("Years from present inspection")
    ax.set_ylabel("Condition index of bridge deck (%)")
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="upper right", fontsize=8.3, handlelength=2.8)
    fig.tight_layout()
    return fig


def fig11():
    lab = ["Detection\naccuracy", "Time\nefficiency", "Interoperability", "Lifecycle\nintegration"]
    conv, prop = [5.0, 4.0, 4.5, 3.0], [6.5, 5.97, 6.5, 4.5]
    ang = np.linspace(0, 2 * np.pi, 5)
    fig, ax = plt.subplots(figsize=(5.0, 4.5), subplot_kw={"polar": True})
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.plot(ang, prop + prop[:1], "-o", color=NAVY, lw=2, ms=6, label="Proposed SDDE-QRF")
    ax.fill(ang, prop + prop[:1], color=NAVY, alpha=0.08)
    ax.plot(ang, conv + conv[:1], "--s", color="#7a8087", lw=1.8, ms=6, label="Conventional workflow")
    pad = {"fc": "white", "ec": "none", "pad": 0.8}
    for a, p, c in zip(ang, prop, conv):
        ax.text(a, p + 1.15, f"{p:.2f}" if p == 5.97 else f"{p:.1f}", ha="center", va="center", fontsize=8.8, bbox=pad)
        ax.text(a, c - 1.2, f"{c:.1f}", ha="center", va="center", fontsize=8.8, bbox=pad)
    ax.set_xticks(ang[:-1], lab, fontsize=9)
    ax.tick_params(axis="x", pad=15)
    ax.set_ylim(0, 10)
    ax.set_yticks([2, 4, 6, 8, 10], ["2", "4", "6", "8", "10"], fontsize=7.5, color="#666666")
    ax.set_rlabel_position(36)
    ax.grid(color=GRID, lw=0.7)
    ax.spines["polar"].set_color(MID)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncols=2, fontsize=8.8)
    fig.tight_layout()
    return fig


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default="figures")
    ap.add_argument("--dpi", type=int, default=600)
    ap.add_argument("--formats", nargs="+", default=["tif"])
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for i in range(1, 12):
        fig = globals()[f"fig{i}"]()
        for ext in args.formats:
            kw = {"pil_kwargs": {"compression": "tiff_lzw"}} if ext == "tif" else {}
            fig.savefig(out / f"Fig.{i}.{ext}", dpi=args.dpi, facecolor="white", **kw)
        plt.close(fig)
    print(f"11 figures written to {out}")
