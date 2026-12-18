# LamborMBot Fork · MBot Forklift

I designed this dual-servo forklift for the **University of Michigan’s MBot Classic**. Two horizontal servos fit beside the LiDAR and lift a common carriage through **130 mm** of vertical travel. The attachment uses five printed parts and the robot’s existing mounting holes.

<p align="center">
  <img src="docs/prototype.jpg" width="47%" alt="My assembled MBot forklift with a yellow mast, two horizontal servos and lowered forks">
  <img src="docs/stacking.png" width="46%" alt="CAD stacking study with intermediate fork positions, a 130 mm stroke and a 2.2 mm nominal gap">
</p>

*The prototype is on the left and the CAD stacking study is on the right. The blue overlays mark intermediate fork positions. The predicted clearance is 2.2 mm at the tightest point.*

**[Explore the interactive project](https://sylvesterzhang007.github.io/mbot-forklift/)** · [Browse the hardware](hardware/)

Scroll to pick up a pallet, place it on a second block and back away. In the [six-step assembly guide](https://sylvesterzhang007.github.io/mbot-forklift/#assembly), scroll in either direction or select a step to inspect it. The last two steps zoom in on the pinions and the adjustable skid. Use the travel control to inspect each millimetre of lift. Open `index.html` locally from the project folder to explore the same animations.

The yellow and black finish reminded me of a Lamborghini, so I combined **Lambor** and **MBot** to name the attachment **LamborMBot Fork**. **F125H** is the CAD revision. This independent project has no affiliation with Lamborghini.

[Build guide](docs/build.md) · [CAD and print files](hardware/) · [Geometry source](src/) · [Clearance calculation](docs/clearance.md)

## Why two servos?

An off-center load can twist the carriage against its guides. I put a drive at each end of the carriage so both sides lift together. Each servo turns one 30-tooth pinion directly on its horn. The shafts face outward, so the two motors rotate in opposite directions when viewed from their respective shaft ends.

I separated the mast from the servo brackets so each part has a flat printing face. The split also lets me replace a bracket without reprinting the mast. An adjustable skid under the front deck limits forward pitch when the load moves ahead of the wheels.

## Start here

1. **Check the interface.** The mount is sized for the MBot Classic, a pair of DYNAMIXEL XL330-M288-T servos and matching module-1 racks and pinions. Compare your deck and hardware with the [mounting dimensions](docs/build.md#check-the-fit).
2. **Print five parts.** Choose the three pre-arranged 3MF plates below or the individual STL files. All dimensions are in millimetres.
3. **Assemble and align.** Check that the carriage slides freely by hand before fitting the pinions. Then check both motor directions with a short unloaded lift.

| Print plate | Parts | Orientation |
| --- | --- | --- |
| [01 · Mast](hardware/01_Mast.3mf) | One fixed mast | Both guide faces and the crossbar on the bed |
| [02 · Fork and brackets](hardware/02_Fork_and_Seats.3mf) | One carriage and two different brackets | Each bracket rests on its four-hole face |
| [03 · Skid](hardware/03_Skid.3mf) | One adjustable anti-tip skid | Flat back down, pads up |

![Mast, fork carriage and servo bracket with orthographic dimensions in millimetres](docs/parts.png)

## Where the last 10 mm went

The target load is a 100 mm cube on a 20 mm pallet. That leaves 10 mm of the 130 mm stroke to work with. The forks move about 6.11 mm before touching the pallet. The pallet then seats on the inclined tines, leaving its near edge about 1.67 mm lower than the far edge. That leaves **2.22 mm of nominal clearance** over a second load.

This is a rigid-body CAD estimate. Chassis pitch, fork deflection and pallet variation can reduce the gap. I have yet to establish a measured clearance under load or a payload rating.

[See the geometry and assumptions](docs/clearance.md) or run `python src/clearance.py` with standard Python.

## Modify the design

The [STEP files](hardware/) open individually in CAD. To rebuild the five parts from the [Python source](src/), use Python 3.12 in a fresh environment.

```sh
python -m pip install -r src/requirements.txt
python src/build.py --output build
python src/check_parts.py
```

Each run replaces the five matching STEP and STL files under the chosen output directory. Choose a new directory to keep previous results.

- `build/step` contains one solid per part, translated to a local origin.
- `build/stl` contains meshes oriented for printing, with the bottom of each mesh at Z = 0. Import at 100% in millimetres.

The exporter reopens each STEP to check the solid, bounds and volume. It checks each STL for a single closed volume, bed contact and agreement with CAD volume to within 0.2%. These checks do not measure running clearance or verify load capacity.

### Part definitions

The main dimensions and part definitions are in [forklift.py](src/forklift.py). X points forward, Y points up and positive Z points toward the display. Side A is the display side. The skid uses its own local frame.

| Part | Function | Print orientation |
| --- | --- | --- |
| `01_Twin_Mast` | `mast()` | Rails and crossbar face down |
| `02_Fork_125` | `fork()` and `tines()` | Tine undersides face down |
| `09_Seat_B` | `bracket(B)` | Four-hole face down |
| `10_Seat_A` | `bracket(A)` | Four-hole face down |
| `H24_Skid` | `skid()` | Deck contact face down, pads up |

For example, changing `TINE_LENGTH` shifts the tip stop and changes the length of the ramp. Check clearance at the tip and at the mast before printing a revised fork. The small differences between A and B in `GUIDE_X` and `RACK_HOLE_X` preserve the rack alignment.

Only my forklift attachment is distributed here. The MBot, actuators, transmission hardware and pallet are shown for context. You supply the hardware and motor control.

## Author and licences

Designed by [Sylvester](https://github.com/SylvesterZHANG007).

[Hardware · CERN-OHL-P-2.0](LICENSE.md#cern-ohl-p-20) · [Software · MIT](LICENSE.md#mit) · [Notices and photo rights](LICENSE.md)

The prototype photo is © 2026 SylvesterZHANG007. All rights reserved.
