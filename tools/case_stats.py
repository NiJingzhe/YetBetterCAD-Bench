"""B-rep statistics of every rebuild.step in a code-case folder -> stats.csv.

Usage: python tools/case_stats.py data/cases-sample-300 build/code_cases_stats.csv
"""
import csv
import sys
from collections import Counter
from pathlib import Path

from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_EDGE, TopAbs_SOLID
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import (GeomAbs_Plane, GeomAbs_Cylinder, GeomAbs_Cone, GeomAbs_Sphere,
                         GeomAbs_Torus, GeomAbs_BSplineSurface)
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib

from step_mesh import load_step

SURF = {GeomAbs_Plane: "plane", GeomAbs_Cylinder: "cylinder", GeomAbs_Cone: "cone",
        GeomAbs_Sphere: "sphere", GeomAbs_Torus: "torus", GeomAbs_BSplineSurface: "bspline"}


def count(shape, kind):
    e, n = TopExp_Explorer(shape, kind), 0
    while e.More():
        n += 1
        e.Next()
    return n


def stats(shape):
    types = Counter()
    e = TopExp_Explorer(shape, TopAbs_FACE)
    while e.More():
        types[SURF.get(BRepAdaptor_Surface(TopoDS.Face(e.Current())).GetType(), "other")] += 1
        e.Next()
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, g)
    box = Bnd_Box()
    BRepBndLib.Add_s(shape, box, False)
    lo, hi = box.CornerMin(), box.CornerMax()
    out = {"faces": sum(types.values()), "edges": count(shape, TopAbs_EDGE),
           "solids": count(shape, TopAbs_SOLID), "volume": round(g.Mass(), 4),
           "size_x": round(hi.X() - lo.X(), 4), "size_y": round(hi.Y() - lo.Y(), 4),
           "size_z": round(hi.Z() - lo.Z(), 4)}
    out.update({f"n_{k}": types.get(k, 0) for k in list(SURF.values()) + ["other"]})
    return out


if __name__ == "__main__":
    root, out = Path(sys.argv[1]), sys.argv[2]
    rows = list(csv.DictReader(open(root / "mapping.csv", encoding="utf-8-sig")))
    res = []
    for r in rows:
        try:
            s = stats(load_step(root / r["rebuild_step"]))
        except Exception as e:
            print(r["id"], "FAILED", e)
            continue
        res.append({"id": r["id"], "source_case": r["source_case"],
                    "code_lines": sum(1 for _ in open(root / r["model_py"])),
                    "code_bytes": r["model_py_bytes"], **s})
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]))
        w.writeheader()
        w.writerows(res)
    print(len(res), "cases ->", out)
