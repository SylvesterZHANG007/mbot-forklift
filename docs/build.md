# Build Lamborghini Fork for the UMich MBot Classic

[Project overview](../README.md) · [Clearance study](clearance.md)

All dimensions are in millimetres. **A** is the side with the display. **B** is the opposite side. The brackets and racks are handed. Keep their labels visible until assembly is complete.

## Check the fit

| Interface | Design dimensions | What to check |
| --- | --- | --- |
| Mast | 152.2 wide × 168 tall, ear centres 99 apart | Four Ø3.4 through-holes. Use the second hole inward from each outer edge on both decks. |
| Deck posts | Ø10 × 5 knobs | Keep the outermost post holes free and check knob access. |
| Servo bay | 35 wide × 23.2 deep | The nominal case is 34 wide × 23 deep. Test cable exit and horn access. |
| Bracket back | Four Ø1.6 holes on 30 × 16 centres | Check the screw heads and the nearby LiDAR base. |
| Bracket feet | Ø3.4 holes, rear foot 50 behind and 10.5 outboard | Use both attachment points on each bracket. |
| Rack interface | Two Ø2.0 holes on 5 centres at each rack end | The carriage has matching Ø2.16 holes. Check your hardware before printing. |
| Skid | 94 × 14 × 20.8, four Ø2.7 pilots | Outer screws are 80 apart and inner adjusters are 56 apart. |

The narrowest nominal gap from a servo bracket to the LiDAR base is about 0.73 mm. The closest servo case sits about 0.43 mm inside the deck outline. Measure your hardware if you have a different LiDAR mount or deck revision.

![Three dimensioned views of the mast, 125 mm fork and display-side bracket](parts.png)

## Printed parts

| Qty | Part | CAD | Print mesh |
| ---: | --- | --- | --- |
| 1 | Mast | [STEP](../hardware/01_Twin_Mast.step) | [STL](../hardware/01_Twin_Mast.stl) |
| 1 | Carriage with two 125 mm tines | [STEP](../hardware/02_Fork_125.step) | [STL](../hardware/02_Fork_125.stl) |
| 1 | Bracket B | [STEP](../hardware/09_Seat_B.step) | [STL](../hardware/09_Seat_B.stl) |
| 1 | Bracket A | [STEP](../hardware/10_Seat_A.step) | [STL](../hardware/10_Seat_A.stl) |
| 1 | Anti-tip skid | [STEP](../hardware/H24_Skid.step) | [STL](../hardware/H24_Skid.stl) |

The [three 3MF plates](../hardware/) contain the same five parts on a 220 × 220 bed. Choose your printer, filament and process in the slicer. Use 100% scale and keep the supplied orientation. Place supports where needed under guide lips, the fork and bracket overhangs. Clear the rack channels and nut pockets after printing. The mast ears point up, and the mast face towards the forks rests on the bed.

## Hardware to supply

| Qty | Item | Location |
| ---: | --- | --- |
| 2 | XL330-M288-T servos with horns | Horizontal, one on each side of the LiDAR |
| 2 | Module-1 pinions, 30 teeth | One per horn, no spacer |
| 1 pair | Matching A and B racks, about 170.55 overall | Teeth towards the rear of the chassis |
| 2 | M3 × 20 | Front feet and upper mast ears |
| 1 | M3 × 12 | Rear foot B |
| 1 | Display mount screw, length to suit | Rear foot A adds 4 to the clamped stack |
| 3 | M3 nuts | Two front feet and rear foot B |
| 2 each | M2.5 × 14 and M2.5 nuts | Lower ears and middle deck |
| 4 | M3 × 16 | Two skid clamps and two adjusters |
| 1 set | Servo, pinion and rack fasteners | Check the actual threads, head sizes and usable depth |

## Assembly

1. **Fit the brackets.** Seat an M3 nut in each front foot. Lower the servos into their brackets with the output shafts near the front and the horns facing out. Connect the leads and secure the cases. Leave the pinions off for now.
2. **Attach the mast.** Put the upper ears under the top deck and the lower ears on top of the middle deck. The ear holes line up vertically. The two deck patterns differ by about 0.47 mm, so use M2.5 screws below. Start the front and rear screws loosely, then tighten alternately. Keep the original thread engagement at the display mount without bottoming out.
3. **Insert the racks.** Slide each rack down from the top with the narrow end first and the teeth facing the rear of the MBot. Match A to the display side.
4. **Attach the forks.** Align the lower ends of the racks, position the carriage and install two screws per side. Move the unloaded carriage through the stroke by hand. Check for binding and clear any stray support material.
5. **Fit the pinions.** With the carriage level and supported, establish the servo zeros. Fit one pinion directly to each horn. Check the tooth engagement on both sides.
6. **Adjust the skid.** Follow the section below. Make sure both wheels roll freely before testing the lift.

![Rack profile, pinion on side A and pitch radius of 15 mm](drive.png)

## Set the travel

Each turn moves a rack by 30π mm. A 130 mm stroke needs 8.67 radians, or about **496.6°** per shaft. Choose a position mode capable of covering that travel. Verify the signs of the two commands on a short, slow, unloaded motion. Stop both drives if the two rack ends lose alignment or a guide binds. Establish limits on the assembled mechanism before applying a load. Controller code and tuning are outside this mechanical release.

## Adjust the skid

Tap the four Ø2.7 pilot holes for M3. Fit the outer screws from above and the two inner adjusters from below. Start with the adjuster tips projecting 4.5 mm above the skid. The nominal unloaded floor gap is **0.5 mm**.

Unload the forks, loosen the outer screws and turn the two adjusters equally. With 0.5 mm thread pitch, half a turn changes the gap by 0.25 mm. Tighten the outer screws alternately, then measure under both pads on a level surface. Check again for drag.

![Skid mounting position, screw spacing and nominal 0.5 mm floor gap](skid.png)
