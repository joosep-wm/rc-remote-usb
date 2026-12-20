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
| Grip circumference | 135 mm at the top, 138 mm at 40 mm below the top, 133 mm at 85 mm, 143 mm at the bottom flare. These values are for the grip with no grooves |
| Grip height | 110 mm along the grip. The grip leans back by 15 degrees |
| Finger grooves | 3 grooves on the front of the grip, for the middle, the ring, and the little finger. Each groove is 21 mm long and 2 mm deep. The centres are 44 mm, 65 mm, and 86 mm below the top of the grip |
| Palm notches | 27 notches across the back of the grip, from 14 mm to 92 mm below the top. Each notch is 1.2 mm wide, 0.6 mm deep, and 7.7 mm long across the seam. The notches are 3 mm apart |
| Head | 120 mm long, 58 mm high, 50 mm wide |
| Rest position | The remote lies on its left side. It has no stand and no lanyard loop |

Axes of the CAD: X points forward, Y points left, Z points up. The split plane is Y = 0.

## Sealing principle

The head has one sealed volume that holds all electronics.
No moving part goes through the wall of the sealed volume.
The grip is outside the sealed volume. It holds only the USB receptacle and its cable.

- The wheel and the trigger are outside the sealed volume. Their bearings and springs get wet, so they are stainless steel.
- Each of them carries a diametric magnet that turns in front of a closed wall.
- The AS5600 sensor sits inside the sealed volume, behind that wall, on the axis of the magnet.
- The wall between the magnet and the sensor is 1.2 mm thick.
- The buttons seal with their own O-rings. Potting seals the USB wires.

## Steering wheel

| Topic | Decision |
| --- | --- |
| Diameter | 50 mm, 28 mm wide, 36 knurl grooves |
| Material | Rigid print with a knurled surface. A TPU tire is a possible later change |
| Travel | 35 degrees to each side of center, with a hard end stop on each side |
| Return | One catalog torsion spring, Gutekunst T-18584R: stainless, wire 1.0 mm, inner diameter 11.5 mm, 5.25 coils |
| Bearings | Two S6800ZZ stainless steel bearings, 10x19x5 mm. This is a standard size |
| Sensor resolution | About 800 steps from lock to lock (12 bits for 360 degrees, 70 degrees used) |
| Magnet to chip gap | 1.9 mm: 0.5 mm air, 1.2 mm wall, 0.2 mm air. The sampled gap reaches 2.67 mm with the wheel pulled out by 0.5 mm, the board lifted by 0.2 mm and tilted by 0.15° |

Mechanism:

1. The right housing half has a blind cup that points into the housing. The cup is 10 mm deep and has a 19.1 mm bore.
2. The cup goes on as a well beyond the bearings. The well is 11.2 mm in diameter and 6.6 mm deep.
3. The bottom of the well is the 1.2 mm sensor wall. The cup bottom around it is 2.4 mm thick.
4. The two bearings sit in the cup. The wheel shaft, 10 mm in diameter, turns in the bearings.
5. The shaft is one printed part with the wheel. It goes 6.1 mm past the inner bearing, into the well.
6. The magnet sits in the end of the shaft. It is 3.6 mm from the inner bearing, along the axis.
7. A collar on the shaft sits outside the outer bearing. A retaining ring covers the collar and the outer bearing. The collar has 0.5 mm of axial play under the ring.
8. The collar and the pocket of the ring have 45 degree cones. The cones stop the wheel, and they print with no support.
9. The retaining ring has two halves, because the collar is wider than the hole of the ring.
10. Four M3 x 8 countersunk screws hold the ring halves in heat-set inserts in the right half. Four holes in the wheel web give access to these screws.
11. The screws sit 4.8 mm from the split of the ring. Each countersink has a full rim of 0.8 mm or more.
12. The ring lies on the flat part of the side face. It does not reach the chamfer of the head.
13. The lower ring half has two stop blocks. A rib inside the wheel hits a block at 35 degrees.
14. The spring sits on the shaft between the ring and the wheel hub. The shaft is 9.2 mm in diameter from the collar to the hub, also inside the coil.
15. The two legs of the spring point up. Each leg leans out by 10 degrees, so the legs make a V of 20 degrees.
16. The upper ring half has two posts, and the wheel has two prongs. They stand outside the two legs. Each leg presses outward on one post and one prong.
17. A prong pushes its leg inward when the wheel turns. The other leg stays on its post.
18. The posts are 9.5 mm to 12.5 mm from the coil, along the leg. The prongs start at 16 mm. So a prong passes outside the other post, and a ring half can go on 2.5 mm off the axis.
19. A shoulder of 1.2 mm on the ring keeps the coil above the lower end of the prongs. The posts are 0.6 mm higher than the hub face.
20. A drain notch at the lowest point of the cup and of the lower ring half lets water out. The notch goes to the bottom of the well.

The gap between the magnet and the sensor chip must stay in the range from 0.5 mm to 3 mm.
The AS5600 status register reports a magnet that is too weak or too strong. Use it to check the gap on the first build.

The S6800ZZ bearing is hardened stainless steel, and it is magnetic. A steel part near the magnet takes a part of the field away from the sensor.
So the magnet sits outside the bearing, 3.6 mm beyond it. A pull on the wheel moves the magnet 0.5 mm towards the bearing.
`make check` tests that each steel part is 3 mm or more from each magnet, at each end of the axial play.
The field at the chip with the bearing at 3.6 mm is not calculated and not measured. Read the angle over a full turn on the first build.

The channel for the chip goes through the back of the cup, from the rear to the wheel axis. It is 5.9 mm wide and its floor is the level of the sensor wall.
The wall is 1.2 mm only where the channel crosses the well. This zone is round and 11.2 mm in diameter.

The drain works only when the remote is upright. In the rest position, on the left side, the water stays in the cup.
Hardened stainless steel resists rain water, but it can rust in salt water. Hold the remote upright to empty the cup.

## Throttle trigger

| Topic | Decision |
| --- | --- |
| Movement | Pull for forward, push for reverse |
| Travel | 25 degrees pull, 12 degrees push, with a hard end stop on each side |
| Shape | A blade with a concave pull face, and a front hook that is open below, as on current radios |
| Finger gap | 30 mm between the pull face and the front hook, for a finger in a winter glove. Current radios have 17 mm to 20.5 mm. The finger contact is 32 mm below the pivot |
| Pull face | Concave, with a radius of 34 mm. Its tip leans 7.5 mm forward |
| Trigger to grip | 9.9 mm at full pull |
| Reach to the pull face | 81.7 mm from the back of the grip at rest, 67.3 mm at full pull |
| Reach to the front hook | 111.7 mm from the back of the grip at rest, 116.2 mm at full push |
| Return | One catalog torsion spring, Gutekunst T-18459R: stainless, wire 0.8 mm, inner diameter 7.2 mm, 5.25 coils |
| Sensor | A magnet in the pivot faces a 1.2 mm closed wall, with the second AS5600 behind it |
| Magnet to chip gap | 2.1 mm: 0.5 mm air, 1.2 mm wall, 0.4 mm air. It is 2.7 mm at most: the trigger at the left end of its play and the board loose in its bay |

The trigger sits in an open slot of the housing, outside the sealed volume. The slot is 14.6 mm wide.
The trigger is 14 mm wide, so it has 0.3 mm of axial play to each side. The two walls of the slot stop it.
At the right end of the play, the magnet is 0.2 mm from the sensor wall. At the left end, the trigger is 0.1 mm from the end of the pin.
The finger pulls on the blade and pushes the front hook to drive backwards. The distances are at the height of the finger contact.
The shape copies measured copies of stock triggers (Kyosho KT-531P, Futaba T3PV) and the Futaba 10PX patent drawings, scaled by 1.06 for a large hand. Only the finger gap is wider.
The pivot is in front of the finger contact, by 5 mm. On those radios it is 5 mm to 7 mm behind it. So the finger contact here moves back and 5 mm up on a full pull.

The pivot has two different sides, because the magnet must sit on the pivot axis:

- Left side: a steel dowel pin, 3 mm x 16 mm, sits in a blind hole of the left half and goes into the trigger. The trigger turns on 4.2 mm of the pin. The end of the pin is 3.4 mm from the magnet.
- The hole in the left half is 3.0 mm, so the pin is a press fit. The pin lies on the bottom of this hole, so the hole sets its depth.
- The hole in the trigger is 3.3 mm, so the trigger turns on the pin.
- Right side: the trigger has a printed journal, 10 mm in diameter, that turns in a socket of the right half. The socket is 10.6 mm in diameter.
- The magnet sits in the end of the journal. The bottom of the socket is the 1.2 mm sensor wall.

This is a change from the first plan, where one pin rests in both halves.

A sector on top of the trigger hub turns in a wider sector of the slot. The ends of that sector are the end stops.
The spring sits around the pin in a pocket of the trigger. A sleeve of the left half, 5.8 mm in diameter, goes around the pin and into the coil.
The legs of the spring point forward through a window in the hub. The upper leg is level. The lower leg points down by 15 degrees.
The window has one side on each leg. Each side goes on as a lug of the trigger.
The left half has two ribs in front of the lugs: one above the upper leg and one below the lower leg.
A pull moves the upper leg down, and a push moves the lower leg up. The other leg stays on its rib.
The upper lug is 2.7 mm long, at the left face, and the left half has a relief above the slot for it.
The upper lug is 0.1 mm higher than the slot ceiling. So the ceiling of the left half is 0.4 mm higher from the split plane to the relief, and the lug passes below it with 0.3 mm when the halves close. The lower lug goes from the floor of the pocket to the left face.
A boss of the left half stands around the sleeve. It is 0.7 mm long and goes 0.4 mm into the pocket. It keeps the coil below the top of the upper lug.
The lower rib goes 0.5 mm past the split plane. It stays below the lower leg when the trigger is at the right end of its axial play.
The lugs go to the left face of the trigger, so they print on the bed.

## Return springs

Both springs are catalog parts of Gutekunst Federn. The shop gives a price for one piece. The components file has all catalog values.

| Value | Wheel spring | Trigger spring |
| --- | --- | --- |
| Part number | [T-18584R](https://www.federnshop.com/en/products/torsion_springs/t-18584r.html) | [T-18459R](https://www.federnshop.com/en/products/torsion_springs/t-18459r.html) |
| Material | Stainless steel 1.4310 | Stainless steel 1.4310 |
| Winding | Right-hand | Right-hand |
| Wire | 1.0 mm | 0.8 mm |
| Coil | 11.5 mm inside, 13.5 mm outside | 7.2 mm inside, 8.8 mm outside |
| Coils | 5.25 | 5.25 |
| Leg position | 90 degrees | 90 degrees |
| Leg length | 50 mm | 45 mm |
| Largest torque | 119.48 N mm | 61.92 N mm |
| Largest angle | 155.45 degrees | 125.94 degrees |
| Mandrel | 9.2 mm to 10.3 mm | 5.8 mm to 6.5 mm |
| Price for one piece on 2026-12-10 | 5.11 EUR | 5.11 EUR |

The catalog legs do not fit. Cut the legs of the wheel spring to 18.5 mm and the legs of the trigger spring to 14.5 mm, from the coil.
The wheel spring leg can be 18 mm to 19 mm long.

- The free spring is an L. The two legs are tangent to the coil, one at each end, and 90 degrees apart.
- The seat presses the legs together to a V. The V is 20 degrees for the wheel and 15 degrees for the trigger.
- This winds the wheel spring by 70 degrees and the trigger spring by 75 degrees. The legs press outward.
- Each leg lies on two stops: one on the fixed part and one on the moving part. The stops are outside the legs.
- The moving part pushes one leg towards the other leg. This winds the coil more. The catalog allows a load in this direction only.
- At the centre, the two legs press on the stops of the moving part with the same torque, in opposite directions. So the part has one rest position.
- A turn to one side lifts one leg off its fixed stop. The full torque of the spring then turns the part back. This is the same on both sides.

The winding direction follows from the geometry of the stand-in, and `make check` tests it.
The wire goes from the tip of the first leg, around the coil, to the tip of the second leg. On this way it rises and turns counterclockwise. That is a right-hand coil.
A leg that moves on in this sense adds wire to the coil. The seat moves the two legs by 70 or 75 degrees in this sense, and a push on one leg adds to it.

| Position | Wound angle | Torque | Part of the catalog limit |
| --- | --- | --- | --- |
| Wheel at the centre | 70 degrees | 54 N mm | 45 % |
| Wheel at 35 degrees | 105 degrees | 81 N mm | 68 % |
| Trigger at neutral | 75 degrees | 37 N mm | 60 % |
| Trigger at full pull, 25 degrees | 100 degrees | 49 N mm | 79 % |
| Trigger at full push, 12 degrees | 87 degrees | 43 N mm | 69 % |

The torque is the wound angle times the rate. The rate is the largest torque divided by the largest angle: 0.77 N mm for each degree for the wheel and 0.49 for the trigger.
The wheel torque of 54 N mm is about 2.2 N at the rim of the wheel. For a horizontal pull, the initial trigger force is 37 N mm / 32 mm, about 1.16 N. At full pull the same contact point is about 27 mm below the pivot, giving 49 N mm / 27 mm, about 1.8 N. Both estimates exclude friction.
The bending stress at full travel is 820 MPa in the wheel spring and 980 MPa in the trigger spring. The catalog limit is about 1220 MPa.
The inside of the coil gets smaller when the spring winds: 10.6 mm for the wheel and 6.7 mm for the trigger at the catalog limit. Each mandrel is smaller than that.

## Sensors and dev board

| Part | Position | Mount |
| --- | --- | --- |
| Wheel sensor board | Right half, behind the cup, chip on the wheel axis | The near end sits in a pocket under the seam wall. The far end lies on two posts. A finger of the left half stands behind the far end, beside the connector, and its toe lies over the board |
| Trigger sensor board | Right half, in a bay beside the trigger slot, chip on the pivot axis | The board slides into the bay from the back. Two 45 degree faces hold its edges. A finger of the left half stands behind it |
| Dev board | Right half, under the top wall, USB socket to the rear | Two ledges and two end stops in the right half, one fin of the left half, and the LED boss above |

The sensor board is the Seeed Grove AS5600 board. Its outline in the CAD comes from the Eagle file of Seeed.

- The board is 40 mm x 20 mm. The chip is 10 mm from the near end. The connector is on the other side, at the far end.
- The connector is a right-angle type. Its mouth faces the far end of the board, so the plug of the cable goes on beyond that end.
- The CAD has a stand-in for the plug and the first bend of the wires: 10 mm x 5 mm, and 8 mm long from the mouth.
- The finger of the wheel sensor board is 3.4 mm wide and stands at the upper edge of the board. The connector and the plug are 0.45 mm and 1.6 mm from it.
- The board has three holes of 2.2 mm in round ears: two at the far end and one at the near end. No pin goes into these holes.
- The far end of the wheel sensor board points to the rear and down by 15 degrees. In that position the far end is in the open part of the cavity.
- The pocket of the wheel sensor board has 0.25 mm of clearance at the sides and 0.3 mm above the board. The seam wall above the pocket is 3.35 mm thick.
- Nothing presses the wheel sensor board to the sensor wall. The toe lets the far end lift by 0.2 mm, and the seam wall lets the near end lift by 0.3 mm. This limits tilt while leaving room to slide the board in.
- The end of the pocket has no clearance. The board stops there with its chip on the wheel axis. The finger is 0.2 mm behind the board.
- The far end of the trigger sensor board points up by 7 degrees. In that position the wall below the board is 2.4 mm or more.
- The room above the trigger sensor board has two 45 degree sides. Its ceiling is the sensor wall.
- The ceiling prints as a bridge of 17.5 mm between the two sides. A bridge can sag, so the gap to the chip is 0.4 mm.
- The trigger sensor board has 0.3 mm of clearance on each side, below it, and under the 45 degree faces.
- A roof of 0.6 mm closes the rear part of the bay. It is a bridge of 21.3 mm.
- The dev board and the USB plug sit fully below the seam wall. The top of the plug is 5.8 mm below the top face.
- No screw is above the dev board and the plug. The top edge of the head has no screw for 66 mm.
- The RGB LED of the dev board sits 1.2 mm below a round window in the top wall. The window is 4 mm in diameter and 1.2 mm thick.
- The window is the bottom of a cone in the top wall. The cone is 7.2 mm deep and 10 mm wide at the top face.
- The window stands upright in the print, so it is 3 lines of the nozzle. The cone holds about 0.3 cm3 of rain.

Each board has a path into the right half. The right half lies with its outer side down, and "down" is towards it.
`make check` moves each board along its path in steps of 1 mm, against the right half and the boards that are in it.

| Part | Path |
| --- | --- |
| Trigger sensor board | Straight down into the cavity, 47 mm behind its seat. Then one straight slide of 47 mm along the bay, to the front wall of the bay |
| Wheel sensor board | Straight down into the cavity, 23 mm behind its seat. Then one straight slide of 23 mm along the board, to the end of the pocket |
| Dev board | Straight down on the two ledges, with the USB plug in its socket |

The dev board needs one move. Each sensor board needs two moves, because the seam wall covers the near end of its seat.
No board needs a tilt, and no board goes around a corner.

## Wires

The CAD has a round stand-in for each wire bundle and for the USB cable. `make check` tests that no stand-in intersects a part.
A stand-in shows that one path exists. A real wire is flexible and takes its own path.

| Bundle | From | Stand-in diameter | Path length | Cut length |
| --- | --- | --- | --- | --- |
| Steering | Wheel sensor board | 3.5 mm | 35 mm | 60 mm |
| Throttle | Trigger sensor board | 3.5 mm | 43 mm | 70 mm |
| Brake | Left back button | 2.8 mm | 70 mm | 100 mm |
| Flip side | Right back button | 2.8 mm | 58 mm | 80 mm |

- Each cut length is the path length plus 20 mm for the two ends, to the next 10 mm. `electrical/harness.yml` has the cut lengths.
- Each bundle bends with a radius of 6 mm. The wires of a sensor go straight for 9 mm beyond the plug.
- Four bundles end below the dev board, in 4 rows along the board. The middle of each row is 3.75 mm below the board.

The section USB-C port describes the path of the USB cable.

## Buttons

| Button | Position | Half | Operated by |
| --- | --- | --- | --- |
| Brake | Back of the head | Left | Thumb of the grip hand |
| Flip side | Back of the head | Right | Thumb of the grip hand |

Each button sits in a round hole with one flat, in a flat panel that is 3.0 mm thick.
The data sheet gives a hole of 12 mm, with 11.6 mm from the flat to the far side. The CAD adds 0.1 mm on each side for the print: 12.2 mm and 11.8 mm.
The flat points to the left. The data sheet allows a panel of 3.5 mm at most.
Each hole is fully in one housing half. The centers of the two back buttons are 24 mm apart.
The nut sits in a round recess of 18.2 mm in the seam wall. A tube with a 1 mm wall fits around the nut.

## Housing

| Topic | Decision |
| --- | --- |
| Split | Left half and right half, on the vertical plane through the grip |
| Print | FDM on a Bambu Lab X1C with a 0.4 mm nozzle. Each half prints with its outer side on the bed |
| Head edges | Chamfer of 3.4 mm on each side. A chamfer prints on the bed without support |
| Material | PETG. ASA is optional for long use in strong sun. PLA+ is for test prints only |
| Wall | 2.4 mm, which is 6 lines of a 0.4 mm nozzle |
| Seam wall | 5.5 mm wide along the seam of the head, and 13.75 mm wide at each screw |
| Seal | Silicone O-ring 94 x 2 mm in a groove of 307 mm around the head. The ring stretches 1.8 % and has no joint |
| Gasket groove | 2.5 mm wide, 1.5 mm deep, in the right half. The left half has a flat face |
| Grip | Outside the sealed volume. It is solid in the CAD, except for the USB chamber |
| Fasteners | 9 M3 x 10 cap screws into brass heat-set inserts, outside the gasket loop |
| Head screws | 6 screws around the gasket, 5 mm inside the seam outline. The heads are in wells of the left half. The inserts are in the right half |
| Grip screws | 2 screws beside the USB recess, 103 mm down the grip, and 1 screw at the back of the grip, 52 mm down. The heads are in wells of the right half. The inserts are in the left half |
| Pegs | 2 pegs of the left half sit in holes of the right half: one in the nose below the trigger and one at the front of the grip, 54.5 mm down, on the ridge between two finger grooves. Each peg is 5 mm in diameter and 4 mm long |
| Hand zone | The first 97 mm of the grip, from the head down. No screw and no well is under the fingers in this zone. One well is at the back of the grip, on the right side |
| Screw heads | Each head is fully inside the outer shape |
| Inserts | Each hole is 4.6 mm deep and tapers from 5.23 mm to 5.05 mm. Each hole has 2 mm of plastic around it |
| Screw spacing | 70 mm maximum between two neighbour screws along the gasket. The largest distance is 66.5 mm |
| Status LED | The dev board sits with its LED under a thin window in the top wall |

The gasket goes around each screw on the inner side.
All 6 head screws press on the gasket. The 3 grip screws and the peg of the grip hold the grip, where no gasket is.
A peg holds the halves in line. It does not pull them together.

The left hand lies on the back, the left side, and the right side of the grip. The palm is on the left side, and the fingers go around the front.
So the heads of the grip screws are on the right side. Two screws are below the hand. One screw is at the back of the grip, at the middle of the hand zone.
This screw halves the span of the grip seam that has no screw. Its well is on the right side of the back, between the thumb and the finger tips.
The heads of the head screws are on the left side of the head, above the hand.

The rule for the screw spacing is 70 mm. The seam wall is a stiff beam, so it holds the squeeze of the cord over this distance:

1. The groove is 1.5 mm deep, so the 2 mm cord is squeezed by 0.5 mm. A cord of 60 Shore A presses back with about 0.7 N on each mm of its length. This value is an estimate.
2. The seam wall between two screws is a beam on two supports. The cord loads it along its length.
3. `make check` cuts the seam wall of each half at three places of the largest span. The weakest section has a second moment of area of 4527 mm4.
4. PETG has a modulus of about 2000 MPa. The beam bends by 5 q L^4 / (384 E I) = 0.020 mm in the middle of the span of 66.5 mm.
5. This is 4 % of the squeeze. The rule of the check is 5 % at most.

PETG creeps under a constant load. With one third of the modulus, the wall bends by 0.06 mm, and the cord keeps 0.44 mm of squeeze.

## USB-C port

The port is a small panel jack with a wire pigtail: Adafruit 6153. A 90 degree USB-C plug with a 4-wire pigtail goes into the dev board. A solder joint in the head connects the two pigtails.
Its position protects it from rain, and the wire tunnel has a potted feedthrough.

- The jack sits at the bottom of the grip and faces down. Its face is 10 mm deep in a round recess of 18 mm. The wall of the recess is a drip edge.
- The jack has an M11 thread with two flats, a flange of 13.8 mm, and a hex nut of 14 mm across the flats.
- The two halves close around the thread. The flange sits in the recess, below a panel of 4 mm. The nut sits in a hex pocket above the panel. So the halves hold the jack, and no tool tightens the nut.
- The jack has a 5.1 kOhm resistor on each CC pin, so a USB-C host gives it power. Only VBUS, D-, D+, and GND go to the dev board.
- The space above the panel is a chamber that is outside the sealed volume. It can get wet. It is 13 mm x 18 mm and ends 8 mm below the head.
- The cable of the jack leaves the chamber through a tunnel in the left half, 3 mm below the seam face. The tunnel is 7 mm x 6 mm and 18 mm long.
- The tunnel goes below the gasket and ends in the sealed volume of the head.
- The grip seam has no gasket, so water gets into the chamber through the seam. The tunnel is in the left half only, so it is the place for the seal.
- The first 10 mm of the tunnel is a 6.9 mm round bore. The [6153](https://www.adafruit.com/product/6153) has separate leads. An O-ring around the bundle leaves gaps between wires. Fill the bore and the gaps with waterproof potting compound. This makes jack replacement difficult.
- The model assumes a 4.5 mm bundle and perfect adhesion. Test the actual insulation and printed bore before assembly.
- Above the tunnel, the cable goes up to the joint. The joint is 18 mm long and 7 mm in diameter.
- Above the joint, the pigtail of the plug goes up and turns to the plug. The plug turns its cable to the side, towards the left half, above the rows of the other wires. The cable bends with a radius of 8 mm.

IP65 is a target for the head. The geometry check assumes a continuous seal and cannot establish an ingress rating.
Water can reach the recessed USB contacts. Dry the port before connecting a cable.

## Printed parts

| Part | File | Print orientation | Supports |
| --- | --- | --- | --- |
| Left housing half | `housing_left` | Outer side on the bed | Under the grip, in the 6 screw wells, and in the USB recess |
| Right housing half | `housing_right` | Outer side on the bed | Under the grip, in the cup, in the 3 screw wells, in the USB recess, and under the seam wall |
| Wheel with shaft | `wheel` | Web on the bed, shaft up | None |
| Upper ring half | `ring_upper` | Housing side on the bed | None |
| Lower ring half | `ring_lower` | Housing side on the bed | None |
| Trigger | `trigger` | Left side on the bed | In the spring pocket |

The head is 50 mm wide and the grip is 35 mm to 38 mm wide. The grip is 6 mm to 7.5 mm above the bed, so it needs support.
The left side of the trigger has a chamfer, because it lies on the bed.
The trigger sensor bay of the right half needs no support. Its faces are 45 degree faces and bridges.
The seam wall over the entry of the bay has a 45 degree face below it. Block the supports inside the bay and its entry in the slicer.
The fin and the two fingers of the left half need no support. The fin is a 45 degree gusset under the top wall. The base of each finger is a rib from the side wall.
The pegs stand on the seam face of the left half, so they need no support.
The finger of the wheel sensor board is 3.4 mm x 10 mm and stands 28 mm above the side wall.
Each screw well is 1.9 mm from the outline, so its mouth cuts through the chamfer of the edge.
The two edges beside the mouth are thinner than 0.8 mm. They are about 1 mm high, except at one well, where one edge is 2 mm high. A slicer can leave them out.
This is true for 5 of the 6 head screw wells and for the 3 grip screw wells.
The grip is solid in the CAD. The slicer fills it with infill.
The finger grooves and the palm notches run across the print layers, so their walls are upright in the print and need no support.
The bearing shoulder of the cup is a flat ring of 1.55 mm. It prints on the support in the cup.

`make cad` writes one STEP file for each part in its assembly position and one STL file in its print orientation.
It also writes `remote.step` with all printed parts and all purchased parts.
It also writes `reach_test.stl`: the outer shape and the trigger in its rest position, as one solid piece.
It also writes four test pieces. Each one is a cut of a housing half.

| File | Content |
| --- | --- |
| `tunnel_test.stl` | Section of the left half around the USB feedthrough. Test the seal on wire scraps before potting the jack |
| `wheel_test.stl` | The right half around the cup, 52 mm x 42 mm, with the 4 inserts of the ring and the posts of the wheel sensor board |
| `trigger_test_right.stl` | The right half around the slot, 66 mm x 39 mm, with the socket, the sensor bay, and 3 inserts |
| `trigger_test_left.stl` | The left half around the slot, with the pin hole, the spring seat, the nose peg, and 3 screw wells |

## Assembly

[assembly.md](assembly.md) gives the assembly steps, the tools, and the checks.

## Verification

`make check` builds the assembly and tests these rules. It fails if one rule is broken.

- Each printed part is one valid solid and fits a 256 mm print volume in its print orientation.
- The STL mesh of each printed part is on the true surface. The check measures the 300 largest triangles and accepts 0.05 mm.
- No two parts intersect at rest. This includes the purchased parts, the wire bundles, and the USB cable.
- The wheel turns to 35 degrees each way with no collision. It collides 0.5 degrees later.
- The trigger turns to 25 degrees pull and 12 degrees push with no collision. It collides 0.5 degrees later.
- The trigger is free over 0.3 mm of axial play to each side. A slot wall stops it 0.1 mm later. The magnet stays 0.1 mm or more from the sensor wall.
- The wheel and the trigger are 0.3 mm or more from each fixed printed part at rest.
- The left half closes over the trigger with no collision. The check moves the left half 15 mm away in steps of 1 mm.
- The moving leg of the trigger spring does not touch the housing. The resting leg does not touch the trigger.
- The moving leg of the wheel spring does not touch the ring or the housing. The resting leg does not touch the wheel.
- Each leg of each spring presses on its two stops. A leg that opens by 2 degrees towards its free position intersects both stops.
- Each lug of the trigger holds its spring leg. The check tests each lug alone, outside the hub.
- A turn of 4 degrees of the wheel or the trigger, to each side, pushes one leg towards the other leg. The other leg stays free of the moving part.
- The seat winds each spring in the winding direction of its coil, by the preload angle. The check calculates this from the leg positions.
- The preload plus the travel is inside the largest angle of the catalog, for the wheel, the pull, and the push.
- Each mandrel is inside the range of the catalog and smaller than the wound coil. The check measures each mandrel on the printed part, at the middle of the coil.
- The two stops hold the full wire of each leg. This is true at each end of the axial play of the coil and of the moving part.
- The trigger stays 6 mm or more from the grip at full pull.
- The ring stops the wheel after 0.5 mm of axial play.
- Each ring half goes on along the shaft, 2.5 mm off the axis, and then slides to the axis, with no collision. The spring legs are pressed together by 4 degrees each.
- With full axial play and a loose board, the wheel gap must stay at or below 2.7 mm and the trigger gap at or below 3 mm. The wheel reserves 0.3 mm for print and assembly variation. The check lifts the board and then tilts it around its far end, until the housing stops it.
- Each sensor wall is 1.2 mm. Each magnet to chip gap is 0.5 mm to 3 mm. Each chip is on the magnet axis.
- The housing holds the wheel chip within 0.25 mm of the magnet axis. A board that moves 0.3 mm along its face collides.
- Each steel part is 3 mm or more from each magnet, at each end of the axial play. The steel parts are the bearings, the springs, the pin, and the screws.
- Each board and the USB plug go into the right half on a path with no collision. Each sensor board has the plug of its cable on it. Each path is a straight move down of 30 mm and then one straight slide or none. The steps are 1 mm.
- The closed housing holds each board. A board that moves 1 mm in one of 6 directions collides with a housing half.
- The closed housing has one sealed cavity that holds the dev board and both sensors. The cavity is in the head. No part of it is in the grip.
- The USB chamber is not a part of the sealed cavity.
- The gasket groove is one closed loop, 2.5 mm wide. The sealed cavity is inside the loop on the split plane.
- The left half has a flat face over the whole groove.
- Each screw is outside the gasket loop. Neighbour screws along the gasket are 70 mm apart at most.
- The seam wall bends by 5 % of the cord squeeze at most over the largest span. The Housing section gives the calculation.
- No housing screw is under the fingers in the first 97 mm of the grip. A screw in this zone is 14 mm or more behind the grip axis, under the palm. The grip screws have their heads on the right side.
- The right half holds each peg. A peg that moves 1 mm in one of 4 directions collides with the right half.
- Each button hole is fully in one half, in a flat panel of 2.4 mm to 3.2 mm. The check measures the panel over the depth of the nut recess. A tube with a 1 mm wall fits around each nut.
- The pigtail of the USB jack reaches the joint in the head, with 20 mm for the splice.
- Each of the 13 inserts has 2 mm of plastic around it. Each housing screw head is inside the outer shape.
- Each screw well has 0.8 mm of plastic around the screw head.
- Each ring countersink has a full rim of 0.8 mm.
- The LED window is 1.2 mm.
- The wall of the sealed volume is 2.4 mm. The check measures on a mesh and accepts 2.25 mm. The sensor walls, the LED window, the button holes, and the sealed tunnel have their own rules.
- The wheel, both ring halves, the trigger sensor bay with its entry, the fin, and the two fingers print with no support. The check tests each finger from the side wall to its tip.
- For this rule, each layer of 0.2 mm lies on the layer below, on a 45 degree face, or on a bridge of 25 mm at most.
- The check lets a layer grow by 0.22 mm and ignores a strip below 0.05 mm. So it accepts a face up to about 53 degrees from the vertical and a ledge of 0.25 mm.
- No section of a housing half has a closed void below 1.5 mm2. A slicer cannot print such a pit.

OCC gives an overlap that is too small for some pairs of solids. So the check calculates each overlap two times and takes the larger value:
one time with the whole part and one time with a piece of it around the smaller part.

`make render` writes images of the assembly, the sections, and the halves to `build/cad/`.

The check does not test these points:

- The coils of the springs. Only the legs are in the motion test.
- The winding sense of a real spring. The stand-in has the sense of the components file.
- The clip of the retaining ring. The CAD cuts the ring at the edge of the flat side face, so the ring lies on the flat face by construction.
- The reach of the finger to the trigger.
- The path of the wires and the USB cable during assembly. Each stand-in is a stiff round in its final position.
- The path of the buttons, the wheel spring, and the wheel during assembly.
- The free leg angle of a real spring and its tolerance. The catalog page gives the leg position of 90 degrees.
- The field at the wheel sensor with the steel bearing 3.6 mm from the magnet.
- The force of the cord. The value of 0.7 N for each mm is an estimate.
- The hand. The zone of 97 mm is an estimate for a large hand.
- The force that holds the grip closed between its screws.
- The printability of the two housing halves outside the trigger sensor bay, and of the trigger. The supports in this document are a plan.

## Test sequence

1. Print `reach_test` with supports and a low infill. Check the fit of the grip in the hand, the positions of the finger grooves, and the reach of the finger to the two bars of the trigger loop.
2. Print `wheel_test`, the wheel, and the two ring halves. Check the bearing fit and spring. Measure the board thickness and dry-fit the sensor under the shelf. It should slide to the stop without flexing. Remove support residue before adjusting the 0.3 mm clearance. With both bearings installed, check magnet status and angle across the full sweep both seated and pulled out. Repeat with the halves closed to include the retaining toe.
3. Print `trigger_test_right`, `trigger_test_left`, and the trigger. Close the two pieces with 3 screws. Then check the pivot, the spring, and the end stops.
4. Print both halves, close them with a paper towel inside, and spray the housing with a shower for 5 minutes.

### Wheel spring creep test

The upper ring carries the two stationary posts. A second wheel alone misses those posts. Use the same PETG spool, orientation, perimeters and infill as the working parts.

1. Print a second `wheel_test`, `ring_upper`, `ring_lower` and `wheel`. Fit four inserts, four ring screws, two bearings and a T-18584R trimmed as in [assembly](assembly.md). Omit the magnet and electronics for the heated rig. Keep the first assembly at room temperature as a control.
2. Before assembly, measure across the outer faces of the two posts at their tips. Mark the measuring points and photograph them with a scale. After assembly, cycle the wheel 20 times. Mark the centre on the rim and housing. Release from each stop five times and record the spread. Measure the tangential pull at the 25 mm rim at 10° each way with a small spring scale. Record each rig's own baseline.
3. Leave both springs installed at normal centred preload. Put the test rig in a temperature-controlled filament dryer or dedicated test oven. Check the actual temperature beside the part with a separate probe, including overshoot, before loading. Support the housing with the wheel free. Start with 24 hours at 50 °C. Follow the equipment's operating limits. [Temperature control guidance](https://help.prusa3d.com/article/drying-filament_332086)
4. Cool the assembled rig to room temperature for two hours. Repeat the checks on both rigs. If stable, extend exposure to 72 hours total at 50 °C, cool and repeat. Inspect for cracking, leaning, rubbing and spring escape. After the last run, remove the spring and remeasure the post spacing after an hour unloaded.
5. Proposed V1 rejection criteria are any missed return or visible damage, centre shift over 1° (0.44 mm at the rim), over 15% loss of pull in either direction, or over 0.2 mm permanent change in post spacing. Repeat borderline readings and compare with the control. If force drops with stable post spacing, check the wheel prongs and free spring angle too.

This is a screening test. It gives no conversion from hours at 50 °C to service life. If the posts spread permanently, increase the root section and rerun the sweep and ring installation checks.

## Open points

Measure before the final print. The CAD uses an estimate for each of these values:

- The nut of the push button: 16 mm across, 2 mm thick. The height of the bezel: 4.6 mm, scaled from the drawing.
- The 90 degree USB plug: 12 mm from the socket face, 12.4 mm wide, 6.5 mm thick, with a cable of 3.5 mm. It is a generic part with no drawing. Buy it first and measure it.
- The grouped wires of the USB jack occupy an estimated 4.5 mm diameter.
- The thickness of the Grove sensor board: 1.6 mm. No drawing states it.
- The plug of the Grove cable: 10 mm x 5 mm, and 8 mm long beyond the connector with the bend of the wires.
- The fit of the bearing in the cup and of the shaft in the bearing. The CAD has 0.1 mm and 0.05 mm clearance.
- The axial play of the wheel: 0.5 mm. If the wheel binds, check for debris and a raised bearing shoulder before changing the play. Check the sensor gap again after any adjustment.
- The fit of the dowel pin in the left half and in the trigger. The CAD has a 3.0 mm hole and a 3.3 mm hole.
- The fit of the trigger journal in its socket. The CAD has 0.3 mm clearance on the radius.

Design risks. Each of these can force a change of the design or of a purchased part:

- The shaft of the wheel is printed as part of the wheel, and its layers run across the shaft. The thinnest sections are the 10 mm shaft at the outer bearing and the 9.2 mm shaft under the ring. By an estimate with 25 MPa between layers, a force of about 135 N at the rim breaks the shaft. The 8 mm shaft broke at about 70 N. A hard drop on the wheel can still break it. Print the shaft with solid infill.
- The two posts of the upper ring half are 3 mm x 3 mm and 9.1 mm high. The spring presses on each of them with about 5 N all the time. This is about 10 MPa of constant bending in PETG. The posts can creep over months, and faster in a hot car. Then the wheel centers with less force. The fix is thicker posts.
- A printed wall can leak between its layers. The gasket does not help there. The shower test finds this. The fix is more perimeters and a higher print temperature.

Checks on the test prints:

- Print quality:
  - The roof of the trigger sensor bay and the sensor wall are bridges of 21.3 mm and 17.5 mm. Check them for sag.
  - The seam wall has flat overhangs above the board pockets when the right half prints. Above the wheel sensor board it is 3.35 mm thick, and 1.85 mm under the groove.
  - The bearing shoulder of the cup prints on support. A rough shoulder moves the wheel out and uses a part of the axial play. Sand it.
  - The end stop of the trigger is a face of 2 mm x 15 mm. The stop blocks of the wheel are 13 degrees wide. The finger of the wheel sensor board is a post of 3.4 mm x 10 mm, 28 mm high. Check them for strength and wear.
  - The collar that holds the wheel is 0.6 mm wider than the hole of the ring on each side. Check that a pull on the wheel does not break it.
- Fit and assembly:
  - The wheel sensor board slides 23 mm with 0.6 mm of room under the seam wall and 0.25 mm at each side. Check the path with a real board and its cable. No screw, pin, or clip holds the board. The finger of the left half holds it when the halves are closed.
  - The trigger sensor board has 47 mm of travel in its bay and 0.3 mm of clearance at each side. Check that it slides with the cable connected.
  - The trigger has 0.3 mm of axial play to each side. Sand its sides if it rubs on the slot walls.
  - The legs of the wheel spring must give 0.5 mm when the upper ring half goes on. Pliers cannot reach the lower leg, so a thread holds the legs together during this step. Check this step with the real spring.
  - A rib of the left half and a side of the hub window lie in one plane on each spring leg. The ribs pass the legs only with the trigger at rest. Check that the ribs do not catch the legs when the halves close.
- Feel and hand:
  - The pull face of the trigger is 81.7 mm from the back of the grip. This is for a large hand. If the reach is wrong, move the points of `PULL_FACE` in `cad/layout.py`, and keep 6 mm between the trigger and the grip at full pull.
  - Pull and push the trigger in a winter glove and with a bare finger. The gap is 30 mm. If a bare finger is too loose, a smaller `TRIGGER_FINGER_GAP` moves the front hook back.
  - The positions of the finger grooves are an estimate for a large hand. Change `FINGER_GROOVES` in `cad/layout.py` if a ridge lies under a finger.
  - The palm notches are a strip of 7.7 mm on the seam. If the grip slips, increase `PALM_NOTCH_DEPTH`.
  - The well of the back grip screw is in the hand zone. Remove the screw from `GRIP_SCREWS` if the hand feels it. The thumb can reach the two lower wells of the head screws, 5 mm above the grip.
  - The wheel needs about 2.2 N at the rim and the trigger about 1.16 N at the start of a horizontal pull. Change the angle of the V in `cad/layout.py` if the feel is wrong. A larger V gives less torque. On a pull, friction at the pin can take about 30 % of the spring torque.
  - The springs get a preload of 70 and 75 degrees, and the trigger spring is at 79 % of its largest angle at full pull. Check that the springs do not take a set.
- Shower test:
  - The top edge has no screw for 66.5 mm, and the seam wall bends by 4 % of the cord squeeze there. If it leaks, print the halves again with less warp.
  - The LED window is 3 lines of the print under a cone that holds water. Fill the cone with clear epoxy if it leaks.
  - Check the potting for voids and leaks along each wire after flexing the bundle.
  - The floor of the gasket groove is 1.4 mm thick at one line above the nut recess of the right back button.
- Sensors:
  - The S6800ZZ bearing is magnetic and 3.6 mm from the wheel magnet. The data sheet of the AS5600 allows 0.25 mm between the magnet axis and the chip centre, and the trigger sensor board has 0.3 mm of clearance. Check the angle signal over the full travel of the wheel and the trigger.

## Spring procurement

Buy the standard right-hand stainless springs at catalogue leg length. Trim them during assembly. One remote needs one of each. The [creep test](#wheel-spring-creep-test) uses one extra wheel spring.

| Part | One remote | Remote and test rig |
| --- | ---: | ---: |
| [T-18584R wheel spring](https://www.federnshop.com/en/products/torsion_springs/t-18584r.html) | 1 × €5.11 | 2 × €3.60 |
| [T-18459R trigger spring](https://www.federnshop.com/en/products/torsion_springs/t-18459r.html) | 1 × €5.11 | 1 × €5.11 |
| Catalogue subtotal before tax and shipping | €10.22 | €12.31 |

The extra wheel spring adds €2.09 at catalogue prices. Compare delivered totals including minimum charges.

1. **Gutekunst direct.** Order through the company. The manufacturer accepts small-quantity enquiries at `order@gutekunst-co.com`. Ask for both quantities in one enquiry. [Price request](https://www.federnshop.com/en/service-and-informations/price_request.html)
2. **Varson, Estonia.** Ask the Peetri branch at +372 601 4594 whether it can include these two part numbers in a regular order. Exact stock and local pickup need confirmation. [Varson springs](https://varson.ee/en/springs/)
3. **Rubix.** Both part numbers appear in its European catalogue. Ask whether one branch can supply both in one shipment to Estonia. [Wheel listing](https://at.rubix.com/de/schenkelfeder-rechts/p-G1138000762) and [trigger listing](https://de.rubix.com/de/schenkelfeder-rechts/p-G1138006237)

### Chinese suppliers

For a prototype, request one combined quote for two wheel springs and one trigger spring. Compare the total delivered to Estonia with the Gutekunst offer. Include tooling, sample charges, postage and taxes. The listings below leave the exact delivered price open.

- [Dongguan Jiusheng](https://spring-factory.en.made-in-china.com/product/faBpWQYdHwkz/China-Custom-Torsion-Spring-with-Polishing-and-Laser-Cutting-Process.html) advertises a one-piece minimum and accepts PDF drawings. Ask whether the minimum applies separately to each design and whether the samples require tooling.
- [Xiamen Huanengda](https://huanengda-spring.en.made-in-china.com/product/XncULMqblvWw/China-Precision-Electrophoresis-Black-Stainless-Steel-Torsion-Spring.html) lists stainless spring wire and a sample lead time of 7–10 days after deposit. Confirm the wire grade, finish and minimum quantity for each drawing.
- [Jiangmen Max Springs](https://maxsprings.en.made-in-china.com/product/hZWGmcrUHoRX/China-No-Minimum-OEM-Custom-Torsion-Spring.html) offers stock samples for the cost of shipping. Its stated $100 custom development charge makes the stock option more attractive for three springs.
- [Retail trigger candidate on eBay](https://www.ebay.com/itm/267469841012) lists 0.8 mm wire with a 9 mm outer diameter and a five-coil option. The trigger calls for 8.8 mm and 5.25 turns. Confirm the available combinations, winding, leg geometry and torque before considering a fit trial.

Send the free-state dimensions in [Return springs](#return-springs). Specify right-hand winding, 90° legs, 5.25 turns and stainless spring wire to match 1.4310. Ask for a dimensioned drawing and torque at 70° and 105° deflection for the wheel and 75° and 100° for the trigger. The CAD shows the springs installed under preload with trimmed legs. Use the catalogue drawings for manufacture.

### Enquiry for Gutekunst

**Subject** — Small company order for T-18584R and T-18459R, delivery to Estonia

> Hello,
>
> We are building a handheld controller prototype and would like to purchase standard stainless steel torsion springs through our company in Estonia.
>
> Could you quote two alternative orders, each shipped in one parcel to Estonia?
>
> - One T-18584R and one T-18459R
> - Two T-18584R and one T-18459R
>
> Please confirm stock, expected dispatch time, minimum order quantities or order value, any small-order fees and the lowest available shipping cost. Could you also tell us how to place a first company order and what VAT or account details you need?
>
> If you require a larger order, could you recommend a distributor that sells individual springs in Estonia or elsewhere in the EU?
>
> Thank you,
>
> Joosep

## Other purchasing notes

- The S6800ZZ bearing is a standard part of many bearing shops. This project names no shop for it.
- The [assembly shopping list](assembly.md#parts-to-buy) links to the 94 × 2 mm seal, the Grove cable pack and optional 26 AWG wire. Source the M3 screws and dowel pin separately.
- A cheaper candidate for the two rear buttons is the [Same Sky PB5-M-BK-R-67](https://www.sameskydevices.com/product/resource/pb5.pdf). The drawing on page 3 gives a 10.75 mm flat-to-opposite-edge cutout and 20.15 mm depth including terminals. The [PB2](https://www.sameskydevices.com/product/resource/pb2.pdf) uses 11.6 mm and 15 mm. Trial routing cleared both rear positions. The production CAD and cart use PB2 throughout. Before adopting PB5, measure its nut, check spanner access, change the rear cutouts and rerun the assembly checks.
- Check the [USB plug candidates](assembly.md#parts-to-buy) against the modeled envelope before printing. The cable must exit sideways toward the left half.
