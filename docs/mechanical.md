# Mechanical design

This document records the decisions for the wheel mechanism, the trigger mechanism, and the housing.
A value marked "start value" is an estimate. Adjust it after a test print.

## User and layout

| Topic | Decision |
| --- | --- |
| Grip hand | Left hand holds the grip and pulls the trigger |
| Wheel hand | Right hand turns the wheel, which is on the right side of the head |
| Hand size | Large hand, 20 cm or more, no gloves |
| Grip circumference | 135 mm (start value) |
| Grip height | 105 mm (start value) |
| Rest position | The remote lies on its left side. It has no stand and no lanyard loop |

## Sealing principle

The housing has one sealed volume that holds all electronics.
No moving part goes through the wall of the sealed volume.

- The wheel and the trigger are outside the sealed volume. Their bearings and springs get wet.
- Each of them carries a diametric magnet that turns in front of a closed wall.
- The AS5600 sensor sits inside the sealed volume, behind that wall, on the axis of the magnet.
- The wall between the magnet and the sensor is 1.2 mm thick.
- The buttons and the USB-C receptacle are the only openings. Each one seals with its own O-ring.

## Steering wheel

| Topic | Decision |
| --- | --- |
| Diameter | 50 mm |
| Material | Rigid print with a knurled surface. A TPU tire is a possible later change |
| Travel | 35 degrees to each side of center, with a hard end stop on each side |
| Return | A stainless torsion spring returns the wheel to center |
| Bearings | Two S688ZZ stainless bearings, 8x16x5 mm |
| Sensor resolution | About 800 steps from lock to lock (12 bits for 360 degrees, 70 degrees used) |

Mechanism:

1. The right housing half has a blind cup that points into the housing. The bottom of the cup is the 1.2 mm sensor wall.
2. The two bearings sit in the cup. The wheel shaft, 8 mm in diameter, turns in the bearings.
3. The magnet sits in the end of the shaft and faces the bottom of the cup.
4. A retaining ring, screwed to the outside of the housing, holds the outer bearing and the shaft in the cup.
5. The centering spring and the end stops sit between the wheel and the housing.
6. A drain notch at the lowest point of the cup lets water out.

The gap between the magnet and the sensor chip must stay in the range from 0.5 mm to 3 mm.
The AS5600 status register reports a magnet that is too weak or too strong. Use it to check the gap on the first build.

## Throttle trigger

| Topic | Decision |
| --- | --- |
| Movement | Pull for forward, push for reverse |
| Travel | 25 degrees pull, 12 degrees push (start values) |
| Return | A stainless torsion spring returns the trigger to neutral |
| Sensor | A magnet in the pivot faces a 1.2 mm closed wall, with the second AS5600 behind it |

The trigger sits in an open recess of the housing, outside the sealed volume.
The pivot pin goes through the trigger and rests in both housing halves.

## Buttons

| Button | Position | Operated by |
| --- | --- | --- |
| Brake | Back of the head | Thumb of the grip hand |
| Toggle side | Back of the head | Thumb of the grip hand |
| Spare | Top of the head | Wheel hand |

Each button needs a 12 mm hole in a flat surface. Each hole must be fully in one housing half.
The button is the Same Sky PB4-M-BK-D-67. Its bezel is 17.6 mm in diameter, and its body goes about 16 mm behind the wall.

## Housing

| Topic | Decision |
| --- | --- |
| Split | Left half and right half, on the vertical plane through the grip |
| Print | FDM on a Bambu Lab X1C with a 0.4 mm nozzle. Each half prints with its outer side on the bed |
| Material | PETG. ASA is optional for long use in strong sun. PLA+ is for test prints only |
| Wall | 2.4 mm, which is 6 lines of a 0.4 mm nozzle |
| Seal | Silicone O-ring cord, 2 mm, in one closed loop |
| Gasket groove | 2.5 mm wide, 1.5 mm deep (start values) |
| Fasteners | M3 screws into brass heat-set inserts, outside the gasket loop |
| Screw spacing | 40 mm maximum along the seam |
| USB-C receptacle | Standard, not sealed. See "USB-C port" |
| Status LED | The dev board sits with its LED against a thin wall section |

## USB-C port

The port uses a standard USB-C panel extension cable, not a sealed receptacle.
Its position protects it from rain, and potting keeps the sealed volume closed.

- The receptacle sits at the bottom of the grip and faces down.
- The receptacle sits 10 mm deep in a recess (start value). The wall of the recess is a drip edge.
- Epoxy or silicone fills the space behind the receptacle, so no water passes into the sealed volume.
- The plug of the extension cable connects to the dev board inside the sealed volume.

The port itself is not IP65. A water jet from below can wet the contacts.
Wet contacts with power on them corrode, so dry the port before you connect a cable.

## Assembly

- A soldering iron makes the wire joints and presses in the heat-set inserts.
- Calipers measure the real components and the test prints before the final CAD.

## Test sequence

1. Print the grip shape alone and check the fit in the hand.
2. Print the wheel cup and the wheel, then check the bearing fit, the spring, and the magnet gap.
3. Print both halves, close them with a paper towel inside, and spray the housing with a shower for 5 minutes.

## Open points

- The shaft of the wheel is printed as part of the wheel in the first build. A printed 8 mm shaft can break along the layers.
- The two torsion springs have no specification yet.
- The S688ZZ bearing has no confirmed shop. Find one before the final CAD.
- DigiKey does not sell these parts in a small quantity: M3 x 10 stainless screws, 2 mm silicone O-ring cord, 26 AWG silicone wire. They need a different shop.
- The data sheet of the button does not state that an O-ring seals it to the wall. Check the button when it arrives, and add an O-ring if it has none.
- The heat-set insert has an outer diameter of 5.59 mm. Each screw boss must be about 10 mm in diameter.
- The data sheet of the USB-C extension cable does not state its length or its data rate. Test the USB data connection when the cable arrives.
- The placeholder CAD puts the wheel on the +Y side, which is the left side. The wheel must move to the right side.
