# SPDX-FileCopyrightText: 2026 SylvesterZHANG007
# SPDX-License-Identifier: MIT
"""Check released STL meshes, bed placement, plate contents and nominal gaps."""

from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET

import numpy as np
import trimesh

from clearance import gaps

ROOT = Path(__file__).resolve().parents[1]
LAYOUT = {
    "01_Mast": ["01_Twin_Mast"],
    "02_Fork_and_Seats": ["02_Fork_125", "09_Seat_B", "10_Seat_A"],
    "03_Skid": ["H24_Skid"],
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_plate(plate, expected):
    with ZipFile(ROOT / "hardware" / (plate + ".3mf")) as z:
        require(z.testzip() is None, f"Corrupt plate {plate}")
        root = ET.fromstring(z.read("3D/3dmodel.model"))
    require(root.get("unit") == "millimeter", f"Invalid unit in {plate}")
    objects = {o.get("id"): o for o in root.findall(".//{*}object")}
    items = root.findall(".//{*}item")
    names = [objects[i.get("objectid")].get("name") for i in items]
    require(sorted(names) == sorted(expected), f"Unexpected content in {plate}")
    for item, name in zip(items, names):
        mesh = trimesh.load_mesh(ROOT / "hardware" / (name + ".stl"))
        require(mesh.is_volume and mesh.body_count == 1, f"Invalid mesh for {name}")
        require(abs(mesh.bounds[0, 2]) < 1e-5, f"Invalid print height for {name}")
        require((ROOT / "hardware" / (name + ".step")).is_file(), f"Missing STEP for {name}")
        obj = objects[item.get("objectid")]
        vertices = np.array([[float(v.get(k)) for k in "xyz"]
                             for v in obj.findall(".//{*}vertex")])
        faces = [[int(t.get(k)) for k in ("v1", "v2", "v3")]
                 for t in obj.findall(".//{*}triangle")]
        model = trimesh.Trimesh(vertices, faces, process=False)
        require(model.is_volume and len(faces) == len(mesh.faces)
                and np.isclose(model.volume, mesh.volume)
                and np.allclose(model.bounds, mesh.bounds, atol=1e-5),
                f"Plate differs from STL for {name}")
        matrix = np.fromstring(item.get("transform"), sep=" ").reshape(4, 3)
        placed = vertices @ matrix[:3] + matrix[3]
        require(placed[:, :2].min() >= 0 and placed[:, :2].max() <= 220
                and abs(placed[:, 2].min()) < 1e-5, f"Invalid placement for {name}")
        print(f"OK  {plate} / {name}")


if __name__ == "__main__":
    for plate_name, parts in LAYOUT.items():
        check_plate(plate_name, parts)
    require(np.allclose(gaps(), [2.22, 3.89], atol=0.005), "Nominal gap mismatch")
    require(np.isclose(gaps(129, 1)[0], 0.22, atol=0.005), "Loss case mismatch")
    print("All five print meshes, three plates and clearance examples passed.")
