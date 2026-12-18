# Why 130 mm of travel leaves a 2.22 mm gap

[Project overview](../README.md) · [Build guide](build.md)

I measured the pallet before choosing the fork spacing, entry height and taper. Each opening is 33 mm wide and 15 mm high. The two outside edges span 76 mm. That leaves a 10 mm centre runner and, assuming symmetry, two 12 mm outer runners.

![Measured block, fork entry and full lift with the near and far edge clearances](pallet.png)

## Nominal geometry

| Quantity | Value | Basis |
| --- | ---: | --- |
| Cube edge | 100 mm | Measured |
| Pallet footprint and height | 100 × 100 × 20 mm | Measured |
| Upper and lower deck thickness | 2.5 mm each | Measured |
| Tine projection | 125 mm | CAD |
| Insertion past the front of the pallet | 110 mm | Modelled position |
| Lowered tine underside | 6.47 mm | CAD, relative to floor |
| Tine ramp | 2 mm rise in 120 mm | CAD |
| Vertical stroke | 130 mm | Design travel |

## From stroke to clearance

1. **Entry.** The pallet sits 15 mm from the fork root. The tips extend 10 mm past the far edge so the stops clear the upper deck. The underside of the upper deck is 17.5 mm above the floor.
2. **First contact.** At the far edge the tine surface starts at 6.47 + 3 + 115/60 = 11.39 mm. The forks move 6.11 mm before the load starts to rise.
3. **Seating.** The pallet rotates onto the 1-in-60 incline. Its mast-side edge sits about 1.67 mm below the far edge over the 100 mm depth.
4. **Stacking.** At full travel the near contact height is 130 + 6.47 + 3 + 15/60 = 139.72 mm. Subtract the projected distance to the pallet base and the height of the lower load. The minimum gap is 139.72 − 17.5 cos(arctan(1/60)) − 120 ≈ **2.22 mm**. The far edge clears by about 3.89 mm.

Lift first and then approach the lower block. The intermediate blue positions in the [stacking illustration](stacking.png) show the stroke before approach. They are not simultaneous load positions.

## Withdrawing the forks

In the animation the upper pallet rests flat on the lower cube at a stroke of about 126.11 mm. Pulling back immediately would catch the raised tips on the upper pallet. The carriage therefore descends to **120 mm** while the pallet stays put. At this height the tips have 3.03 mm above them and the tines have 3.97 mm below them inside the openings. The MBot reverses 190 mm at constant fork height and lowers the forks only after the tines have cleared the stack.

These withdrawal clearances come from a rigid CAD sweep with the pallet centred. They describe a different part of the motion from the 2.22 mm gap during approach.

## Check a different stroke or allowance

```sh
python src/clearance.py
python src/clearance.py --stroke 129 --loss 1
```

The second command models 1 mm less stroke plus a hypothetical 1 mm vertical loss. It leaves about 0.22 mm at the near edge. A negative result indicates nominal overlap. The calculator assumes a seated pallet, a level chassis and rigid geometry. You choose the loss term to test a hypothetical error.

The small margin makes a loaded measurement especially useful. Record both pallet-edge gaps together with the payload, actual stroke, floor level and fork deflection. A single successful lift would not establish a payload rating.
