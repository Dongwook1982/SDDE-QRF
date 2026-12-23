"""
Values published in the paper, and the quantities that follow from them.

These counts and times come from the project study, whose raw data are not
public. Running this file checks the arithmetic of Tables 5 to 9. It is NOT an
independent reproduction of the measurements.
"""
import math

INCONSISTENCIES = {  # Table 6: source -> (before, after)
    "BIM models (IFC 4.3)": (120, 65), "GIS/geospatial (CityGML)": (80, 42),
    "IoT/sensor metadata": (95, 50), "FM/COBie handover": (110, 60)}
DETECTION = {  # Table 7: category -> (ground truth, automated TP, manual mean TP)
    "Load capacity": (28, 28, 24), "Material specs": (19, 19, 16), "Fire resistance": (14, 13, 11),
    "Geometric": (9, 8, 6), "IFC completeness": (28, 24, 13), "COBie handover": (18, 3, 2)}
STAGES_MIN = {"IFC ingestion": 4.7, "Rule loading": 0.3, "SHACL validation": 18.4}
MANUAL_MIN = 46.1
LOGISTIC = {"Bridge deck": (0.182, 20.1, 12), "Girders": (0.147, 24.8, 18), "Columns": (0.131, 26.7, 20)}
THRESHOLD = 70.0


def condition(t, k, t0):
    return 100 / (1 + math.exp(k * (t - t0)))


def rul(k, t0, c=THRESHOLD):
    """Time at which C(t) falls to c percent."""
    return t0 + math.log(100 / c - 1) / k


def pct_drop(before, after):
    return 100 * (1 - after / before)


if __name__ == "__main__":
    b, a = (sum(v[i] for v in INCONSISTENCIES.values()) for i in (0, 1))
    for name, v in INCONSISTENCIES.items():
        print(f"Table 6  {name:28s}{v[0]:5d}{v[1]:5d}  -{pct_drop(*v):.1f}%")
    print(f"Table 6  {'Total':28s}{b:5d}{a:5d}  -{pct_drop(b, a):.1f}%")
    gt, auto, man = (sum(v[i] for v in DETECTION.values()) for i in range(3))
    print(f"Table 7  ground truth {gt}; automated {auto} (recall {100*auto/gt:.1f}%, FN {100*(1-auto/gt):.1f}%); "
          f"manual {man} (recall {100*man/gt:.1f}%, FN {100*(1-man/gt):.1f}%)")
    total = sum(STAGES_MIN.values())
    print(f"Table 5  end-to-end {total:.1f} min vs. {MANUAL_MIN} min: -{pct_drop(MANUAL_MIN, total):.1f}%")
    for name, (k, t0, conv) in LOGISTIC.items():
        r = rul(k, t0)
        print(f"Table 8  {name:12s} RUL {r:.1f} yr; conventional {conv}; C(0) = {condition(0, k, t0):.1f}%; "
              f"k -20%/+20%: {rul(.8*k, t0)-r:+.1f}/{rul(1.2*k, t0)-r:+.1f} yr")
    print(f"Reference-model FP rate  12/134 shapes = {100*12/134:.1f}%")
