"""STEP -> triangle mesh via OpenCascade (OCP)."""
import numpy as np
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib


def load_step(path):
    reader = STEPControl_Reader()
    if reader.ReadFile(str(path)) != IFSelect_RetDone:
        raise RuntimeError(f"failed to read {path}")
    reader.TransferRoots()
    return reader.OneShape()


def shape_diag(shape):
    box = Bnd_Box()
    BRepBndLib.Add_s(shape, box)
    return float(box.CornerMin().Distance(box.CornerMax()))


def tessellate(shape, rel_deflection=1e-3, angular=0.3, return_face_ids=False):
    """Return (vertices[N,3], faces[M,3]) with outward-consistent winding, plus the
    B-rep face index of every triangle when return_face_ids is set."""
    BRepMesh_IncrementalMesh(shape, rel_deflection * shape_diag(shape), False, angular, True)
    verts, tris, fids, off = [], [], [], 0
    exp = TopExp_Explorer(shape, TopAbs_FACE)
    while exp.More():
        face = TopoDS.Face(exp.Current())
        fid = len(fids)
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(face, loc)
        exp.Next()
        if tri is None:
            continue
        trsf = loc.Transformation()
        n = tri.NbNodes()
        v = np.empty((n, 3))
        for i in range(n):
            p = tri.Node(i + 1).Transformed(trsf)
            v[i] = (p.X(), p.Y(), p.Z())
        t = np.empty((tri.NbTriangles(), 3), dtype=np.int64)
        for i in range(tri.NbTriangles()):
            t[i] = tri.Triangle(i + 1).Get()
        t -= 1
        if face.Orientation() == TopAbs_REVERSED:
            t = t[:, ::-1]
        verts.append(v)
        tris.append(t + off)
        fids.append(np.full(len(t), fid))
        off += n
    if not verts:
        raise RuntimeError("no triangulated faces")
    if return_face_ids:
        return np.vstack(verts), np.vstack(tris), np.concatenate(fids)
    return np.vstack(verts), np.vstack(tris)


def step_to_trimesh(path, **kw):
    import trimesh
    v, f = tessellate(load_step(path), **kw)
    return trimesh.Trimesh(v, f, process=True)


def brep_edges(shape, rel_deflection=1e-3):
    """Polylines (list of (N,3) arrays) of the shape's real CAD edges: degenerate edges
    and seams (an edge bounding the same face on both sides) are skipped."""
    from OCP.TopAbs import TopAbs_EDGE
    from OCP.collections import IndexedDataMap_TopoDS_Shape_List_TopoDS_Shape_TopTools_ShapeMapHasher as EdgeFaceMap
    from OCP.TopExp import TopExp
    from OCP.BRepAdaptor import BRepAdaptor_Curve
    from OCP.GCPnts import GCPnts_TangentialDeflection
    emap = EdgeFaceMap()
    TopExp.MapShapesAndAncestors_s(shape, TopAbs_EDGE, TopAbs_FACE, emap)
    defl = rel_deflection * shape_diag(shape)
    lines = []
    for i in range(1, emap.Extent() + 1):
        edge = TopoDS.Edge(emap.FindKey(i))
        if BRep_Tool.Degenerated_s(edge):
            continue
        faces = emap.FindFromIndex(i)
        if faces.Size() == 2 and faces.First().IsSame(faces.Last()):
            continue  # seam of a periodic face
        disc = GCPnts_TangentialDeflection(BRepAdaptor_Curve(edge), 0.1, defl)
        n = disc.NbPoints()
        if n >= 2:
            lines.append(np.array([[p.X(), p.Y(), p.Z()] for p in (disc.Value(j) for j in range(1, n + 1))]))
    return lines
