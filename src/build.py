# SPDX-FileCopyrightText: 2026 SylvesterZHANG007
# SPDX-License-Identifier: MIT

"""Export the five printable F125H solids and verify both file formats."""

import argparse
from math import pi
from pathlib import Path

import numpy as np
import trimesh
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_AsIs, STEPControl_Reader, STEPControl_Writer
from OCP.StlAPI import StlAPI_Writer

import forklift as lift
from geometry import bounds, one_solid, transform, volume


def parts():
    """Yield each CAD part with its rotation from STEP coordinates to the print bed."""
    yield "01_Twin_Mast", lift.mast(), pi / 2, (0, 1, 0)
    yield "02_Fork_125", lift.fork(), pi / 2, (1, 0, 0)
    yield "09_Seat_B", lift.bracket(lift.B), pi, (0, 1, 0)
    yield "10_Seat_A", lift.bracket(lift.A), 0, (0, 1, 0)
    yield "H24_Skid", lift.skid(), 0, (0, 1, 0)


def export_step(part, path):
    """Return the CAD solid translated to a local origin for individual export."""
    part = one_solid(part)
    origin = np.round(bounds(part)[:3], 7)
    origin[np.abs(origin) < 1e-6] = 0
    x, y, z = origin
    local = transform(part, 1, 0, 0, -x, 0, 1, 0, -y, 0, 0, 1, -z)
    writer = STEPControl_Writer()
    if writer.Transfer(local, STEPControl_AsIs) != IFSelect_RetDone:
        raise ValueError(f"STEP transfer failed for {path}")
    if writer.Write(str(path)) != IFSelect_RetDone:
        raise OSError(f"Could not write {path}")
    reader = STEPControl_Reader()
    if reader.ReadFile(str(path)) != IFSelect_RetDone or not reader.TransferRoots():
        raise OSError(f"Could not read {path}")
    check = one_solid(reader.OneShape())
    if (abs(volume(check) - volume(local)) > 0.01
            or not np.allclose(bounds(check), bounds(local), atol=1e-5, rtol=0)):
        raise ValueError(f"STEP round trip changed geometry in {path}")
    return local


def export_stl(part, path, angle, axis):
    # Use a finer mesh for the skid's large rounded pads.
    tolerance, angular = (0.007, 0.07) if path.stem == "H24_Skid" else (0.018, 0.12)
    BRepMesh_IncrementalMesh(part, tolerance, False, angular, True)
    writer = StlAPI_Writer()
    writer.ASCIIMode = False
    if not writer.Write(part, str(path)):
        raise OSError(f"Could not write {path}")
    mesh = trimesh.load_mesh(path)
    mesh.update_faces(mesh.nondegenerate_faces())
    mesh.remove_unreferenced_vertices()
    if angle:
        mesh.apply_transform(trimesh.transformations.rotation_matrix(angle, axis))
    mesh.apply_translation(-mesh.bounds[0])
    mesh.vertices[np.abs(mesh.vertices) < 1e-6] = 0.0
    mesh.export(path)

    check = trimesh.load_mesh(path)
    if not check.is_volume or check.body_count != 1 or abs(check.bounds[0, 2]) > 1e-6:
        raise ValueError(f"Expected a closed solid at bed level in {path}")
    if abs(check.volume / volume(part) - 1) > 0.002:
        raise ValueError(f"STL volume differs from CAD by more than 0.2% in {path}")
    print(f"{path.stem}  {check.extents.round(3)} mm  {len(check.faces)} triangles")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("build"))
    output = parser.parse_args().output
    for folder in ("step", "stl"):
        (output / folder).mkdir(parents=True, exist_ok=True)
    for name, part, angle, axis in parts():
        cad = export_step(part, output / "step" / f"{name}.step")
        export_stl(cad, output / "stl" / f"{name}.stl", angle, axis)


if __name__ == "__main__":
    main()
