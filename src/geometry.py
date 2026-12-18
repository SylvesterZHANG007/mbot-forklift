# SPDX-FileCopyrightText: 2026 SylvesterZHANG007
# SPDX-License-Identifier: MIT

"""Small, millimetre-based Open CASCADE helpers for the F125H parts."""

from OCP.Bnd import Bnd_Box
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepBuilderAPI import (
    BRepBuilderAPI_MakeFace,
    BRepBuilderAPI_MakePolygon,
    BRepBuilderAPI_Transform,
)
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRepGProp import BRepGProp
from OCP.BRepPrimAPI import (
    BRepPrimAPI_MakeBox,
    BRepPrimAPI_MakeCone,
    BRepPrimAPI_MakeCylinder,
    BRepPrimAPI_MakePrism,
)
from OCP.GProp import GProp_GProps
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.TopAbs import TopAbs_SOLID, TopAbs_EDGE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt, gp_Trsf, gp_Vec


def elements(shape, kind):
    explorer = TopExp_Explorer(shape, kind)
    while explorer.More():
        yield explorer.Current()
        explorer.Next()


def one_solid(shape):
    solids = list(elements(shape, TopAbs_SOLID))
    if len(solids) != 1 or not BRepCheck_Analyzer(shape).IsValid():
        raise ValueError("Expected one valid CAD solid")
    return solids[0]


def bounds(shape):
    """Return xmin, ymin, zmin, xmax, ymax, zmax without mesh tolerances."""
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, box, False, False)
    return box.Get()


def volume(shape):
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, props)
    return props.Mass()


def transform(shape, *matrix):
    """Apply a rigid 3 x 4 transform in row-major order."""
    pose = gp_Trsf()
    pose.SetValues(*matrix)
    return BRepBuilderAPI_Transform(shape, pose, True).Shape()


def box(x0, y0, z0, x1, y1, z1):
    return BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, z0), gp_Pnt(x1, y1, z1)).Shape()


def cylinder(x, y, z, radius, length, direction=(0, 1, 0)):
    axis = gp_Ax2(gp_Pnt(x, y, z), gp_Dir(*direction))
    return BRepPrimAPI_MakeCylinder(axis, radius, length).Shape()


def chamfer_tool(y, z, sign):
    axis = gp_Ax2(gp_Pnt(0, y, z), gp_Dir(0, sign, 0))
    return BRepPrimAPI_MakeCone(axis, 1.35, 1.9, 0.55).Shape()


def prism(points, delta):
    outline = BRepBuilderAPI_MakePolygon()
    for point in points:
        outline.Add(gp_Pnt(*point))
    outline.Close()
    face = BRepBuilderAPI_MakeFace(outline.Wire()).Face()
    return BRepPrimAPI_MakePrism(face, gp_Vec(*delta)).Shape()


def clean(shape):
    merge = ShapeUpgrade_UnifySameDomain(shape, True, True, True)
    merge.Build()
    return merge.Shape()


def join(first, *others):
    result = first
    for part in others:
        result = BRepAlgoAPI_Fuse(result, part).Shape()
    return clean(result)


def cut(part, tool):
    return BRepAlgoAPI_Cut(part, tool).Shape()


def intersect(a, b):
    return BRepAlgoAPI_Common(a, b).Shape()


def fillet(part, radius, select):
    """Select edges by their bounds so the design does not depend on edge IDs."""
    operation = BRepFilletAPI_MakeFillet(part)
    seen = set()
    for edge in elements(part, TopAbs_EDGE):
        rect = bounds(edge)
        key = tuple(round(value, 5) for value in rect)
        if key not in seen and select(rect):
            operation.Add(radius, TopoDS.Edge_s(edge))
            seen.add(key)
    if not operation.NbContours():
        raise ValueError(f"No edges found for the {radius} mm fillet")
    operation.Build()
    if not operation.IsDone():
        raise ValueError(f"Cannot form the {radius} mm fillet")
    return operation.Shape()
