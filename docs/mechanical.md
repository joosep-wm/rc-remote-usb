# Mechanical design

This document records the decisions for the wheel mechanism, the trigger mechanism, and the housing.
The values are the values of the CAD in `cad/layout.py`. No part is printed yet.
`make check` tests the rules of this document on the built geometry.

## User and layout

| Topic | Decision |
| --- | --- |
| Grip hand | Left hand holds the grip and pulls the trigger |
| Wheel hand | Right hand turns the wheel, which is on the right side of the head |
| Hand size | Large hand, 20 cm or more, no gloves |
| Grip circumference | 135 mm at the top, 138 mm at 40 mm below the top, 133 mm at 85 mm, 143 mm at the bottom flare |
| Grip height | 110 mm along the grip. The grip leans back by 15 degrees |
| Head | 120 mm long, 58 mm high, 50 mm wide |
| Rest position | The remote lies on its left side. It has no stand and no lanyard loop |

Axes of the CAD: X points forward, Y points left, Z points up. The split plane is Y = 0.

## Sealing principle

The housing has one sealed volume that holds all electronics.
No moving part goes through the wall of the sealed volume.

- The wheel and the trigger are outside the sealed volume. Their bearings and springs get wet.
- Each of them carries a diametric magnet that turns in front of a closed wall.
- The AS5600 sensor sits inside the sealed volume, behind that wall, on the axis of the magnet.
- The wall between the magnet and the sensor is 1.2 mm thick.
- The buttons seal with their own O-rings. Potting seals the USB cable.

## Steering wheel

| Topic | Decision |
| --- | --- |
| Diameter | 50 mm, 28 mm wide, 36 knurl grooves |
| Material | Rigid print with a knurled surface. A TPU tire is a possible later change |
| Travel | 35 degrees to each side of center, with a hard end stop on each side |
| Return | One stainless torsion spring: wire 1.0 mm, outer diameter 12 mm, 6.33 coils, free legs 60 degrees apart |
| Bearings | Two 688 plastic bearings, 8x16x5 mm, with POM rings and glass balls. They are not magnetic and do not corrode |
| Sensor resolution | About 800 steps from lock to lock (12 bits for 360 degrees, 70 degrees used) |
| Magnet to chip gap | 1.9 mm: 0.5 mm air, 1.2 mm wall, 0.2 mm air. It is 2.4 mm when the wheel is pulled out |

Mechanism:

1. The right housing half has a blind cup that points into the housing. The cup is 10 mm deep and has a 16.1 mm bore.
2. The bottom of the cup is the 1.2 mm sensor wall. The wall is 9 mm in diameter. The cup bottom around it is 2.4 mm thick.
3. The two bearings sit in the cup. The wheel shaft, 8 mm in diameter, turns in the bearings.
4. The shaft is one printed part with the wheel. The magnet sits in the end of the shaft.
5. A collar on the shaft sits outside the outer bearing. A retaining ring covers the collar and the outer bearing. The collar has 0.5 mm of axial play under the ring.
6. The collar and the pocket of the ring have 45 degree cones. The cones stop the wheel, and they print with no support.
7. The retaining ring has two halves, because the collar is wider than the hole of the ring.
8. Four M3 x 8 countersunk screws hold the ring halves in heat-set inserts in the right half. Four holes in the wheel web give access to these screws.
9. The screws sit 4.8 mm from the split of the ring. Each countersink has a full rim of 0.8 mm or more.
10. The ring lies on the flat part of the side face. It does not reach the chamfer of the head.
11. The lower ring half has two stop blocks. A rib inside the wheel hits a block at 35 degrees.
12. The spring sits on the shaft between the ring and the wheel hub. Its two legs point up and are parallel.
13. The upper ring half has two posts, and the wheel has two prongs. They stand outside the two legs. Each leg presses outward on one post and one prong.
14. A prong pushes its leg inward when the wheel turns. The other leg stays on its post.
15. A shoulder of 1.2 mm on the ring keeps the coil above the lower end of the prongs. The posts are 0.6 mm higher than the hub face.
16. A drain notch at the lowest point of the cup and of the lower ring half lets water out.

The gap between the magnet and the sensor chip must stay in the range from 0.5 mm to 3 mm.
The AS5600 status register reports a magnet that is too weak or too strong. Use it to check the gap on the first build.

The magnet sits 2 mm deep in the bore of the inner bearing. A steel bearing takes a part of the field away from the sensor.
The bearings must be plastic or ceramic for that reason. Do not use an S688ZZ steel bearing.

The drain works only when the remote is upright. In the rest position, on the left side, the water stays in the cup.
The plastic bearings do not corrode in that water. Hold the remote upright to empty the cup.

## Throttle trigger

| Topic | Decision |
| --- | --- |
| Movement | Pull for forward, push for reverse |
| Travel | 25 degrees pull, 12 degrees push, with a hard end stop on each side |
| Finger opening | 25 mm x 28 mm, in a closed loop |
| Loop to grip | 7.9 mm at full pull |
| Pull face | 84.5 mm from the back of the grip at rest, 65.8 mm at full pull |
| Push face | 109.5 mm from the back of the grip at rest, 118.2 mm at full push |
| Return | One stainless torsion spring: wire 0.8 mm, outer diameter 8 mm, 6.33 coils, free legs 60 degrees apart |
| Sensor | A magnet in the pivot faces a 1.2 mm closed wall, with the second AS5600 behind it |
| Magnet to chip gap | 2.1 mm: 0.5 mm air, 1.2 mm wall, 0.4 mm air |

The trigger sits in an open slot of the housing, outside the sealed volume. The slot is 15 mm wide.
The trigger is 14 mm wide, so it has 0.5 mm of axial play to each side.
The finger pulls on the rear bar of the loop and pushes on the front bar. The distances are for the middle of the finger opening.

The pivot has two different sides, because the magnet must sit on the pivot axis:

- Left side: a 3 mm steel dowel pin sits in a blind hole of the left half and goes into the trigger.
- The hole in the left half is 3.0 mm, so the pin is a press fit. The hole in the trigger is 3.3 mm, so the trigger turns on the pin.
- Right side: the trigger has a printed journal, 10 mm in diameter, that turns in a socket of the right half. The socket is 10.6 mm in diameter.
- The magnet sits in the end of the journal. The bottom of the socket is the 1.2 mm sensor wall.

This is a change from the first plan, where one pin rests in both halves.

A sector on top of the trigger hub turns in a wider sector of the slot. The ends of that sector are the end stops.
The spring sits around the pin in a pocket of the trigger. Its legs point forward through a window in the hub.
The window is 8 mm high, so its two sides hold the legs parallel. Each side goes on as a lug of the trigger.
The left half has two ribs in front of the lugs: one above the upper leg and one below the lower leg.
A pull moves the upper leg down, and a push moves the lower leg up. The other leg stays on its rib.
The upper lug is 2.7 mm long, at the left face, and the left half has a relief above the slot for it. The lower lug goes from the floor of the pocket to the left face.
A boss of the left half goes 1.1 mm into the pocket, around the pin. It keeps the coil below the top of the upper lug.
The lower rib goes 1.5 mm past the split plane. It stays below the lower leg when the trigger is at the right end of its axial play.
The lugs go to the left face of the trigger, so they print on the bed.

## Return springs

Both springs have the same form. The components file gives the dimensions.

- The free spring is a V. The two legs are tangent to the coil, one on each side, and 60 degrees apart. The coil is at the point of the V.
- The seat presses the legs together until they are parallel. This winds the coil by 60 degrees, and the legs press outward.
- Each leg lies on two stops: one on the fixed part and one on the moving part. The stops are outside the legs.
- The moving part pushes one leg towards the other leg. This winds the coil more. A torsion spring must take its load in this direction.
- The coil has 6.33 turns when it is free and 6.5 turns in the seat. It is right-hand wound.
- The trigger needs the right-hand spring, because its upper lug is short. The wheel takes each hand.
- Calculated torque: 44 N mm at the center of the wheel and 70 N mm at its stop. 28 N mm at the neutral position of the trigger and 39 N mm at full pull.
- Calculated bending stress at full travel: 760 MPa in the wheel spring and 850 MPa in the trigger spring. The wire has a tensile strength of about 1900 MPa.

## Sensors and dev board

| Part | Position | Mount |
| --- | --- | --- |
| Wheel sensor board | Right half, behind the cup, chip on the wheel axis | The near end sits under a lip. The far end sits on two posts with pins in the two far holes |
| Trigger sensor board | Right half, in a bay beside the trigger slot, chip on the pivot axis | The board slides into the bay from the back. Two 45 degree faces hold its edges. A finger of the left half stands behind it |
| Dev board | Right half, under the top wall, USB socket to the rear | Two ledges and two end stops in the right half, one fin of the left half, and the LED boss above |

The sensor board is the Seeed Grove AS5600 board. Its outline in the CAD comes from the Eagle file of Seeed.

- The board is 40 mm x 20 mm. The chip is 10 mm from the near end. The connector is on the other side, at the far end.
- The board has three holes of 2.2 mm in round ears: two at the far end and one at the near end.
- The far end of the wheel sensor board points to the rear and down by 15 degrees. In that position the far end is in the open part of the cavity.
- The far end of the trigger sensor board points up by 7 degrees. In that position the wall below the board is 2.4 mm or more.
- The room above the trigger sensor board has two 45 degree sides. Its ceiling is the sensor wall.
- The ceiling prints as a bridge of 17.5 mm between the two sides. A bridge can sag, so the gap to the chip is 0.4 mm.
- The trigger sensor board has 0.3 mm of clearance on each side, below it, and under the 45 degree faces.
- A roof of 0.6 mm closes the rear part of the bay. It is a bridge of 21.3 mm and it is 0.25 mm below the wheel sensor board.
- The dev board and the USB plug sit fully below the seam wall. The top of the plug is 5.8 mm below the top face.
- The RGB LED of the dev board sits 1.2 mm below a round window in the top wall. The window is 4 mm in diameter and 1.2 mm thick.
- The window is the bottom of a cone in the top wall. The cone is 7.2 mm deep and 10 mm wide at the top face.
- The window stands upright in the print, so it is 3 lines of the nozzle. The cone holds about 0.3 cm3 of rain.

Each board has a path into the right half. `make check` tests each path against the right half and the boards that are in it.

| Part | Path |
| --- | --- |
| Trigger sensor board | Down into the cavity, 47 mm behind its seat. Then 47 mm forward along the bay, to the front wall of the bay |
| Wheel sensor board | Far end lifted by 6 degrees, 23 mm behind its seat. Down, then forward under the lip, then far end down on the pins |
| Dev board | Straight down on the two ledges |
| USB plug | Down, 8 mm behind and 8.5 mm below its seat. Then up, then forward into the socket |

## Buttons

| Button | Position | Half | Operated by |
| --- | --- | --- | --- |
| Brake | Back of the head | Left | Thumb of the grip hand |
| Toggle side | Back of the head | Right | Thumb of the grip hand |
| Spare | Top of the head | Left | Wheel hand |

Each button sits in a round hole with one flat, in a flat panel that is 3.0 mm thick.
The data sheet gives a hole of 12 mm, with 11.6 mm from the flat to the far side. The CAD adds 0.1 mm on each side for the print: 12.2 mm and 11.8 mm.
The flat points to the left. The data sheet allows a panel of 3.5 mm at most.
Each hole is fully in one housing half. The centers of the two back buttons are 23 mm apart.
The nut sits in a round recess of 18.2 mm in the seam wall. A tube with a 1 mm wall fits around the nut.

## Housing

| Topic | Decision |
| --- | --- |
| Split | Left half and right half, on the vertical plane through the grip |
| Print | FDM on a Bambu Lab X1C with a 0.4 mm nozzle. Each half prints with its outer side on the bed |
| Head edges | Chamfer of 3.4 mm on each side. A chamfer prints on the bed without support |
| Material | PETG. ASA is optional for long use in strong sun. PLA+ is for test prints only |
| Wall | 2.4 mm, which is 6 lines of a 0.4 mm nozzle |
| Seam wall | 5.5 mm wide along the whole seam, and 13.75 mm wide at each screw |
| Seal | Silicone O-ring cord, 2 mm, in one closed loop of 441 mm |
| Gasket groove | 2.5 mm wide, 1.5 mm deep, in the right half. The left half has a flat face |
| Fasteners | 19 M3 x 10 cap screws into brass heat-set inserts, outside the gasket loop |
| Screw heads | In counterbores of the left half. Each head is fully inside the outer shape |
| Counterbore rims | The 8 counterbores of the grip have a chamfer of 0.8 mm, because the palm lies on them |
| Inserts | In bosses of the right half. Each hole is 4.6 mm deep and tapers from 5.23 mm to 5.05 mm. Each hole has 2 mm of plastic around it |
| Grip screws | 7 mm inside the seam outline, because the grip is round. The head screws are 5 mm inside |
| Screw spacing | 40 mm maximum between two neighbour screws. The largest distance is 39.5 mm |
| Status LED | The dev board sits with its LED under a thin window in the top wall |

The gasket goes around each screw on the inner side. The gasket path between two neighbour screws is 49 mm at most.
14 of the 19 screws sit within 9 mm of the gasket. The other 5 hold the nose below the trigger and the USB end of the grip.

## USB-C port

The port uses a standard USB-C panel extension cable, not a sealed receptacle.
Its position protects it from rain, and potting keeps the sealed volume closed.

- The receptacle sits at the bottom of the grip and faces down.
- The receptacle sits 10 mm deep in a round recess. The wall of the recess is a drip edge.
- The recess is 26 mm in diameter. The nut sits 11.5 mm to 17 mm deep, so it needs a socket.
- The nut is a hexagon. The CAD uses 20 mm across the corners. A socket with a wall of 2 mm is 24 mm wide and fits into the recess.
- The product photos show a cap with a tether ring on the thread. The CAD has no cap and no ring.
- The receptacle sits in a panel that is 8 mm thick. The two halves close around its thread. The nut sits in the recess.
- The space behind the panel is a chamber that is outside the sealed volume. It can get wet.
- The gasket loop goes across the grip above the chamber.
- The cable leaves the chamber through a tunnel in the left half, beside the seam. The tunnel is 14 mm x 7.5 mm.
- Potting fills the tunnel around the cable. This potting is the seal of the cable.
- The plug of the extension cable connects to the dev board inside the sealed volume.

The port itself is not IP65. A water jet from below can wet the contacts.
Wet contacts with power on them corrode, so dry the port before you connect a cable.

## Printed parts

| Part | File | Print orientation | Supports |
| --- | --- | --- | --- |
| Left housing half | `housing_left` | Outer side on the bed | Under the grip, in the counterbores, and in the USB recess |
| Right housing half | `housing_right` | Outer side on the bed | Under the grip, in the cup, in the USB recess, and under the seam wall |
| Wheel with shaft | `wheel` | Web on the bed, shaft up | None |
| Upper ring half | `ring_upper` | Housing side on the bed | None |
| Lower ring half | `ring_lower` | Housing side on the bed | None |
| Trigger | `trigger` | Left side on the bed | In the spring pocket |

The head is 50 mm wide and the grip is 35 mm to 38 mm wide. The grip is 6 mm to 7.5 mm above the bed, so it needs support.
The left side of the trigger has a chamfer, because it lies on the bed.
The trigger sensor bay of the right half needs no support. Its faces are 45 degree faces and bridges.
The seam wall over the entry of the bay has a 45 degree face below it. Block the supports inside the bay and its entry in the slicer.
The fin and the finger of the left half need no support. The fin is a 45 degree gusset under the top wall. The base of the finger is a rib from the side wall.
The bearing shoulder of the cup is a flat ring of 1.55 mm. It prints on the support in the cup.

`make cad` writes one STEP file for each part in its assembly position and one STL file in its print orientation.
It also writes `remote.step` with all printed parts and all purchased parts.
It also writes `reach_test.stl`: the outer shape and the trigger in its rest position, as one solid piece.

## Assembly

Tools: a soldering iron for the wire joints and the heat-set inserts, calipers, pliers for the spring legs, and a socket for the USB nut.
Measure the USB nut and print a hex socket for it with a wall of 2 mm. A thin-wall socket from a tool set also fits, if it is 26 mm wide at most.

1. Press 19 inserts into the seam of the right half and 4 inserts into the wheel side of the right half.
2. Glue one magnet into the end of the wheel shaft and one into the journal of the trigger.
3. Connect a Grove cable to each sensor board.
4. Put the trigger sensor board into the cavity behind its bay, with the chip towards the trigger. Slide it forward to the front wall of the bay.
5. Hold the wheel sensor board with the chip towards the cup and the far end lifted. Slide the near end under the lip.
6. Put the far end on the two pins. Melt the pin tips to hold the board.
7. Put the dev board on its two ledges under the top wall, with the USB socket to the rear.
8. Mount each button in its hole, with the O-ring outside and the nut inside.
9. Take the nut and the cap with its tether ring off the USB receptacle. Cut the tether off. The CAD has no room for the ring.
10. Push the plug of the USB cable through the tunnel of the left half, from the chamber side.
11. Put the receptacle in its half hole of the left half. Fill the tunnel around the cable with silicone or epoxy.
12. Solder the wires. Put the USB plug into the cavity behind the dev board, lift it, and push it forward into the socket.
13. Put the cord into the groove. Cut it to length and glue the two ends together on a straight section.
14. Put the trigger spring into the pocket of the trigger. Press the two legs together and put them into the window of the hub.
15. Put the journal of the trigger into the socket of the right half.
16. Press the dowel pin into the left half.
17. Close the two halves. The pin goes into the trigger. One rib of the left half goes above the upper spring leg, and one goes below the lower leg.
18. Fasten the 19 housing screws. Fasten the nut of the USB receptacle with the socket.
19. Push the two bearings into the cup.
20. Slide the wheel spring over the shaft and the collar, up to the wheel hub. Turn its legs down, away from the prongs of the wheel.
21. Put the upper ring half around the shaft from the side, between the collar and the spring. Turn it until its posts are below the prongs.
22. Put the lower ring half around the shaft from below.
23. Turn the spring so that its legs point up. Press the two legs together with the pliers and let them go between the two posts and the two prongs.
24. Push the shaft into the bearings until the ring halves lie on the housing.
25. Fasten the 4 ring screws through the holes in the wheel web.

The trigger sensor board goes in before the wheel sensor board and before the right back button. Its path goes below both.

## Verification

`make check` builds the assembly and tests these rules. It fails if one rule is broken.

- Each printed part is one valid solid and fits a 256 mm print volume in its print orientation.
- No two parts intersect at rest. This includes the purchased parts.
- The wheel turns to 35 degrees each way with no collision. It collides 0.5 degrees later.
- The trigger turns to 25 degrees pull and 12 degrees push with no collision. It collides 0.5 degrees later.
- The moving leg of the trigger spring does not touch the housing. The resting leg does not touch the trigger.
- The moving leg of the wheel spring does not touch the ring or the housing. The resting leg does not touch the wheel.
- Each leg of each spring presses on its two stops. A leg that opens by 2 degrees towards its free position intersects both stops.
- The two stops hold the full wire of each leg. This is true at each end of the axial play of the coil and of the moving part.
- The trigger loop stays 6 mm or more from the grip at full pull.
- The ring stops the wheel after 0.5 mm of axial play. The magnet to chip gap is 3 mm at most with the wheel pulled out.
- Each sensor wall is 1.2 mm. Each magnet to chip gap is 0.5 mm to 3 mm. Each chip is on the magnet axis.
- No steel part is within 1 mm of a magnet. The steel parts are the springs, the pin, and the screws.
- Each board and the USB plug go into the right half on a path with no collision.
- The closed housing holds each board. A board that moves 1 mm in one of 6 directions collides with a housing half.
- The closed housing has one sealed cavity that holds the dev board, both sensors, and the inside of the grip.
- The USB chamber is not a part of the sealed cavity.
- The gasket groove is one closed loop, 2.5 mm wide. The sealed cavity is inside the loop on the split plane.
- Each screw is outside the gasket loop. Neighbour screws are 40 mm apart at most.
- Each button hole is fully in one half, in a flat panel of 2.4 mm to 3.2 mm. A tube with a 1 mm wall fits around each nut.
- A socket with a 2 mm wall fits around the USB nut.
- Each of the 23 inserts has 2 mm of plastic around it. Each housing screw head is inside the outer shape.
- Each counterbore has 0.8 mm of plastic around the screw head.
- Each ring countersink has a full rim of 0.8 mm.
- The LED window is 1.2 mm.
- The wall of the sealed volume is 2.4 mm. The check measures on a mesh and accepts 2.25 mm. The sensor walls, the LED window, the button holes, and the potted tunnel have their own rules.
- The wheel, both ring halves, the trigger sensor bay with its entry, the fin, and the finger print with no support.
- For this rule, each layer of 0.2 mm lies on the layer below, on a 45 degree face, or on a bridge of 25 mm at most.
- The check lets a layer grow by 0.22 mm and ignores a strip below 0.05 mm. So it accepts a face up to about 53 degrees from the vertical and a ledge of 0.25 mm.
- No section of a housing half has a closed void below 1.5 mm2. A slicer cannot print such a pit.

`make render` writes images of the assembly, the sections, and the halves to `build/cad/`.

The check does not test these points:

- The coils of the springs. Only the legs are in the motion test.
- The winding sense of a real spring. The stand-in has the sense of the components file.
- The clip of the retaining ring. The CAD cuts the ring at the edge of the flat side face, so the ring lies on the flat face by construction.
- The reach of the finger to the trigger.
- The wires and the USB cable inside the housing.
- The path of the buttons, the trigger, and the wheel during assembly.
- The melted pin tips of the wheel sensor board. Without them only the lip holds the board against a lift.
- The printability of the two housing halves outside the trigger sensor bay, and of the trigger. The supports in this document are a plan.
- The chamfer on the counterbore rims of the grip.
- The material of the bearings. A steel bearing has the same shape.

## Test sequence

1. Print `reach_test` with supports and a low infill. Check the fit of the grip in the hand and the reach of the finger to the two bars of the trigger loop.
2. Print the wheel cup and the wheel, then check the bearing fit, the spring, and the magnet gap.
3. Print the trigger and the area around the slot, then check the pivot, the spring, and the end stops.
4. Print both halves, close them with a paper towel inside, and spray the housing with a shower for 5 minutes.

## Open points

Measure before the final print. The CAD uses an estimate for each of these values:

- The nut of the push button: 16 mm across, 2 mm thick. The height of the bezel: 4 mm.
- The nut of the USB receptacle: a hexagon, 20 mm across the corners, 5.5 mm thick. Measure it across the flats for the socket.
- The thread of the USB receptacle: 15 mm long, with two flats. The panel and the nut use 13.5 mm of it.
- The plug of the USB cable: 22 mm x 12.4 mm x 6.5 mm. It must pass through the tunnel.
- The Grove sensor board. The outline, the holes, and the part positions come from the Eagle file. Measure a real board with calipers.
- The connector of the Grove sensor board: 10.7 mm x 12.3 mm, 5 mm high.
- The height of the AS5600 chip: 1.75 mm is the maximum of the package.
- The thickness of the XIAO board: 1.2 mm in the STEP model, 1.6 mm in the KiCad file.
- The two torsion springs: coil diameter, coil length, free leg angle, and leg length. Cut the legs to 16 mm and 14.5 mm.
- The fit of the bearing in the cup and of the shaft in the bearing. The CAD has 0.1 mm and 0.05 mm clearance. A plastic bearing has more play than a steel bearing.
- The axial play of the wheel: 0.5 mm. The magnet gap allows 1.1 mm at most. Use more play if the wheel does not return to center.
- The fit of the dowel pin in the left half and in the trigger. The CAD has a 3.0 mm hole and a 3.3 mm hole.
- The fit of the trigger journal in its socket. The CAD has 0.3 mm clearance on the radius.

Design risks:

- The shaft of the wheel is printed as part of the wheel. A printed 8 mm shaft can break along the layers.
- The collar that holds the wheel is 0.6 mm wider than the hole of the ring on each side. A hard pull on the wheel can break it.
- The bearing shoulder of the cup prints on support. A rough shoulder moves the wheel out and uses a part of the axial play.
- The LED window is 3 lines of the print under a cone that holds water. Check it in the shower test. Fill the cone with clear epoxy if it leaks.
- The roof of the trigger sensor bay and the sensor wall are bridges of 21.3 mm and 17.5 mm. Check them for sag on the test print.
- The end stop of the trigger is a face of 2 mm x 15 mm. Check it for wear on the test print.
- The torsion springs get a preload of 60 degrees. The stress and the torque are calculated values. Check that the springs do not take a set.
- The trigger torque of 28 N mm is about 0.7 N at the finger. Use a thicker wire if the trigger feels too light.
- The pull face of the trigger is 84.5 mm from the back of the grip. This is for a large hand. If the reach is too long in the test print, reduce `TRIGGER_PULL` or move `LOOP_CENTER` back, and keep 6 mm between the loop and the grip at full pull.
- The two posts of the upper ring half are 3 mm x 4.5 mm and 10 mm high. The spring presses on them all the time. Check them for creep.
- A rib of the left half and a side of the hub window lie in one plane on each spring leg. Check that the ribs do not catch the legs when the halves close.
- The USB cable leaves the plug to the rear. It has 24 mm to the back wall for its turn down into the grip. Check this with the real cable.
- The cable is 300 mm long. The spare length must fit into the grip.
- The wheel sensor board goes in under the seam wall with a tilt of 6 degrees. Check the path with a real board.
- The trigger sensor board has 47 mm of travel in its bay. Check that it slides with the cable connected.
- The seam wall has flat overhangs above the board pockets when the right half prints. Check the print quality there.
- The floor of the gasket groove is 0.9 mm thick at one line above the nut recess of the right back button.
- The stop blocks of the wheel are 13 degrees wide. Check them for strength on the test print.
- The potting is the only seal of the USB cable. Check it in the shower test.

Purchasing:

- The 688 plastic bearing has no confirmed shop. A full ceramic 688 bearing is a possible replacement.
- DigiKey does not sell these parts in a small quantity: M3 screws, 2 mm silicone O-ring cord, 26 AWG silicone wire, dowel pins. They need a different shop.
- The two torsion springs are custom parts. A spring maker needs the wire, the outer diameter, the 6.33 coils, the hand, the leg length, and the free leg angle of 60 degrees.
- The data sheet of the USB-C extension cable does not state its data rate. Test the USB data connection when the cable arrives.
