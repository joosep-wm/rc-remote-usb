# Assembly

The pictures come from the CAD (`make render`). The earlier parts are pale. The new parts are in colour, out of their place. An arrow shows the way in.
[mechanical.md](mechanical.md) describes the parts. `electrical/harness.yml` gives the wires and the pins.

⚠ marks a check that you must not skip.

## Parts to buy

`components/components.toml` has the full list and the dimensions. `make cart` makes a DigiKey cart from it.

| Part | Count | Source |
| --- | --- | --- |
| Seeed XIAO RP2040 dev board | 1 | [DigiKey 1597-102010428-ND](https://www.digikey.com/en/products/result?keywords=1597-102010428-ND) |
| Seeed Grove AS5600 angle sensor board | 2 | [DigiKey 1597-101020692-ND](https://www.digikey.com/en/products/result?keywords=1597-101020692-ND) |
| Grove cable, 4 pin. The sensor board maybe ships without one | 2 | Seeed or DigiKey |
| Neodymium disc magnet 6 x 2.5 mm, diametric | 2 | [DigiKey 469-1075-ND](https://www.digikey.com/en/products/result?keywords=469-1075-ND) |
| Same Sky PB2 push button, IP67, with nut and O-ring | 3 | [DigiKey 2223-PB2-M-BK-R-67-ND](https://www.digikey.com/en/products/result?keywords=2223-PB2-M-BK-R-67-ND) |
| Adafruit 6153 USB-C panel jack | 1 | [DigiKey 1528-6153-ND](https://www.digikey.com/en/products/result?keywords=1528-6153-ND) |
| 90° USB-C plug with a 4-wire pigtail, cable out of the side | 1 | Generic, for example AliExpress |
| E-Z LOK TH-M30-SV M3 heat-set insert | 13 | [DigiKey 5519-TH-M30-SV-ND](https://www.digikey.com/en/products/result?keywords=5519-TH-M30-SV-ND) |
| Wheel spring Gutekunst T-18584R | 1 | [federnshop.com](https://www.federnshop.com/en/products/torsion_springs/t-18584r.html) |
| Trigger spring Gutekunst T-18459R | 1 | [federnshop.com](https://www.federnshop.com/en/products/torsion_springs/t-18459r.html) |
| S6800ZZ stainless bearing, 10 x 19 x 5 mm | 2 | Generic |
| M3 x 10 cap screw, ISO 4762, A2 | 9 | Generic |
| M3 x 8 countersunk screw, ISO 10642, A2 | 4 | Generic |
| Dowel pin 3 x 16 mm, ISO 2338, stainless | 1 | Generic |
| Silicone O-ring 94 x 2 mm, 60 to 70 Shore A | 1 | Generic |
| NBR O-ring 4 x 1.5 mm, 70 Shore A, for the USB cable | 2 | Generic |
| Silicone wire 26 AWG | 1 m | Generic |

## Materials

[Glues and putty](#glues-and-putty) at the end tells you how to choose the glue, and gives a putty for the USB cable if its O-rings leak.

| Material | Use | Example |
| --- | --- | --- |
| Superglue gel, or two-part epoxy | The two magnets | Any superglue gel |
| Silicone grease | The O-rings on the USB cable | Any O-ring grease |
| Heat-shrink tubing 1.5 mm and 8 mm | The wire joints and the USB joint | |
| Thin strong thread, 0.3 mm braided line | Holds the wheel spring legs together in steps 16 to 19 | |

Do not use hot glue. It softens at about 60 °C in a car in the sun.

## Tools

| Tool | Use |
| --- | --- |
| Soldering iron with an M3 insert tip, about 240 °C for PETG | The heat-set inserts |
| Soldering iron with a fine tip | The wires |
| Hex key 2.5 mm and 2 mm | The housing screws and the ring screws |
| Calipers, side cutter, small file | The spring legs and the wire lengths |
| Vise, or hammer and flat punch | The dowel pin |
| Two tube spanners, 3D printed: 16.2 mm inside, 18.0 mm outside, a 3 mm slot along the side, 30 mm and 14 mm long | The button nuts. The slot lets the tube go on over the wires |
| PC with `picotool` | The firmware |

## A. On the bench, before you start

| | Do | Check |
| --- | --- | --- |
| A1 | Remove the supports from the cup, the screw wells, the USB recess, and the seam wall. | No strings or blobs in the gasket groove. |
| A2 | Sand the bearing shoulder in the cup flat. | A bearing slides in by hand and lies flat. |
| A3 | Cut the legs of the two springs, from the coil: the wheel spring to 18.5 mm, the trigger spring to 14.5 mm. File the burrs off. | The two springs are different parts. The wheel spring has the thicker wire, 1.0 mm. |
| A4 | Put a drop of [magnet glue](#magnets) into the magnet pocket at the end of the wheel shaft and in the journal of the trigger. Press a magnet in. Let the glue cure for 24 h. | ⚠ The magnet does not stand out of the end face. |
| A5 | Flash the firmware into the dev board: hold BOOT while you connect it. | ⚠ `picotool reboot -f -u` restarts the board into boot mode. After you close the housing, this is the only way to flash. |

## B. Inserts

Set the soldering iron with the M3 insert tip to about 240 °C. Put each insert on its hole, and press it straight down slowly with the iron. Stop when the insert is flush with the face, and hold it still for 5 s.

### 1

![Head inserts](images/assembly/01_head_inserts.png)

6 × M3 insert into the seam face of the right half.

### 2

![Ring inserts](images/assembly/02_ring_inserts.png)

4 × M3 insert into the wheel side of the right half.

### 3

![Grip inserts](images/assembly/03_grip_inserts.png)

3 × M3 insert into the seam face of the left half.

## C. Left half: pin and USB jack

### 4

![Pin and USB jack](images/assembly/04_pin_and_jack.png)

1. Press the dowel pin into the left half. Support the half under the hole. The pin stands 4.8 mm out of the sleeve.
2. On the jack: remove the cap and cut off its tether. Cut the JST plug off. Cut the green and the yellow wire short, and insulate each end.
3. Turn the nut on until it is 4.0 mm to 4.3 mm from the flange. Nothing tightens the nut later.
4. Feed the pigtail up through the recess and the chamber. Put a thin layer of grease on the cable, and slide the two O-rings (black) onto it.
5. Feed the pigtail up through the tunnel. Seat the flange in the recess and the nut in its hex pocket.
6. Mark a blunt stick at 5 mm and 10 mm. Push the two O-rings into the round bore at the chamber end of the tunnel. The first ring goes 10 mm deep, to the end of the bore. The second ring goes 5 mm deep.
7. Cut the pigtail 45 mm past the tunnel. Strip 3 mm of the red, white, blue, and black wire.

⚠ Each O-ring is tight on the cable and in the bore. If a ring is loose, or water gets into the head later, use the [cable tunnel putty](#cable-tunnel-putty) in place of the rings.

## D. On the bench: wires to the dev board

Make every solder joint outside the housing.

| | Do | Check |
| --- | --- | --- |
| D1 | Cut the Grove cables to 60 mm (steering) and 70 mm (throttle). Cut the button pairs to 100 mm (brake), 80 mm (toggle side), and 40 mm (spare). Strip 3 mm. | Each length has 5 mm to 15 mm of slack. Up to 10 mm longer is fine. ⚠ Never shorter: the spare pair needs 33 mm of its 34 mm when the halves are open. |
| D2 | Join the 5 ground wires in one splice with one lead to GND. | |
| D3 | Solder each wire to its pad on the bottom face, as `electrical/harness.yml` gives. Lead the wires of D0, D6, and D7 towards the middle. | ⚠ No solder past the D0–D6 edge. The 2.5 mm at each end of the board stay flat. |
| D4 | Plug the Grove cables into the sensor boards. Connect the dev board to the PC. | Both sensors answer. Each button input reads a press when you touch its two wires together. |

## E. Right half

Lay the right half on its outer side. Keep it flat until the halves are closed.

### 5

![Sensor boards](images/assembly/05_sensors.png)

1. Trigger sensor board first: put it in 47 mm behind its bay, chip to the trigger, and slide it forward to the wall.
2. Wheel sensor board: put it in flat 23 mm behind its seat, chip to the cup, and slide it forward to the end of the pocket.

### 6

![Toggle side button](images/assembly/06_toggle_button.png)

1. Put the nut onto the toggle side pair. The nut must be on the pair before you solder.
2. Pass the free ends of the pair out through the button hole.
3. Put the O-ring onto the button, against the bezel. Solder the pair to the button, outside the housing.
4. Push the button into the hole, flat to the left. Pull the pair back inside.
5. Slide the nut along the pair onto the button. Tighten it with the 30 mm spanner, put on over the wires through its slot.

### 7

![Trigger](images/assembly/07_trigger.png)

1. Put the trigger spring into the pocket of the trigger.
2. Press the two legs together and put them into the window of the hub.
3. Put the journal of the trigger into the socket of the right half.

### 8

![Trigger in place](images/assembly/08_trigger_done.png)

⚠ The trigger turns freely. Each spring leg lies on its lug, and the coil sits in the middle of the pocket.

## F. Left half: buttons

Lay the left half beside the right half, with the two top edges together. The spare pair is only long enough in this position.

### 9

![Left half buttons](images/assembly/09_left_buttons.png)

1. Brake button in the back hole: as in step 6, with the 30 mm spanner.
2. Spare button in the top hole: as in step 6, with the 14 mm spanner. Bring the nut on from no deeper than 14 mm below the panel.

## G. Electronics

The dev board connects to the USB jack through a short cable that you make. A 90° plug goes into the dev board. Its pigtail is soldered to the pigtail of the jack from step 4. The joint lies above the tunnel, in the space between the halves.

### 10

![Dev board and USB plug](images/assembly/10_dev_board.png)

1. Cut the pigtail of the 90° plug to 60 mm. Strip 3 mm of each wire. Slide the 8 mm sleeve onto the pigtail of the jack.
2. ⚠ Find the pin of each plug wire and each jack wire with a multimeter: VBUS, D-, D+, and GND. Cheap pigtails often do not use the USB colours, so a red wire is maybe not VBUS. A wrong VBUS wire can damage the dev board.
3. Solder each plug wire to the jack wire of the same pin. On the jack, red is VBUS, white D-, blue D+, and black GND. Put the joints 5 mm apart, and cover each with 1.5 mm tubing.
4. Shrink the 8 mm sleeve over the 4 joints. The joint is 18 mm or shorter.
5. Plug into the dev board, with the cable towards the left half.
6. Put the dev board straight down onto its two ledges, USB socket to the rear. Lay the bundles below the dev board, and the spare pair to its edge.

Test with a USB-C cable in the jack:

- The LED lights, each button reads a press, and the trigger angle changes over the full travel.
- Lay the right half on two blocks. Turn the wheel shaft in the cup from below. The wheel angle changes.
- Both sensor status values show a good magnet.

Disconnect the cable.

## H. Close the housing

### 11

![O-ring](images/assembly/11_cord.png)

Stretch the O-ring evenly along the groove. Press it in first at the corners, then along the straight sections. Push the brake pair, the spare pair, and the USB cable down below the dev board.

⚠ The O-ring lies in the whole groove with no twist. No wire lies on the O-ring or on the seam face.

### 12

![Close the halves](images/assembly/12_close.png)

Turn the left half over on the top edge. Lower it straight down: the pin goes into the trigger 11 mm before the halves meet. Press the last millimetre while you move the trigger gently.

⚠ Keep the trigger at rest. The seam is closed all round.

### 13

![Head screws](images/assembly/13_head_screws.png)

6 × M3 x 10 cap screw from the left side, crosswise, a little at a time. 2.5 mm hex key.

### 14

![Grip screws](images/assembly/14_grip_screws.png)

3 × M3 x 10 cap screw from the right side. Then pull and push the trigger: it returns from each end stop.

## I. Wheel

Keep the right side up, so that the bearings stay in the cup.

### 15

![Bearings](images/assembly/15_bearings.png)

2 × bearing into the cup.

### 16

![Tie the spring legs](images/assembly/16_tie_spring.png)

Tie the two legs of the wheel spring together with the thread (red), 15.5 mm from the coil. The legs are then about 16.5 mm apart, 2 mm closer than in their seat.

The thread keeps the legs inside the posts of the ring halves while the halves go on. Pliers cannot reach there.

### 17

![Spring onto the shaft](images/assembly/17_wheel_spring.png)

Slide the tied spring down the shaft to the hub, with the legs between the two prongs.

### 18

![Ring halves](images/assembly/18_ring.png)

1. Hold the upper ring half 2.5 mm off the axis, posts towards the legs. Slide it along the shaft past the collar, then 2.5 mm to the axis.
2. Put the lower ring half on in the same way from the opposite side.

⚠ The posts are outside the legs and below the thread.

### 19

![Cut the thread](images/assembly/19_cut_thread.png)

Cut the thread and pull it out between the ring and the rim.

⚠ Each leg lies on one post and one prong. The wheel springs back to the centre.

### 20

![Wheel into the bearings](images/assembly/20_wheel.png)

Hold the ring halves together. Push the shaft into the bearings until the ring lies on the housing. The 4 holes in the web are above the 4 inserts.

### 21

![Ring screws](images/assembly/21_ring_screws.png)

4 × M3 x 8 countersunk screw through the web. 2 mm hex key. The wheel turns 35° to each side and returns to the centre.

## J. Calibrate

1. Connect the remote to the PC. Both sensor status values show a good magnet.
2. Record the wheel angle at the centre and at each end stop, through the serial port.
3. Record the trigger angle at rest, at full pull, and at full push.
4. Check each button, the LED, the wheel, and the trigger in the app.

## Glues and putty

Each use has its own needs. Choose any product that meets them. Test it on a scrap first.

Do not use hot glue. It softens at about 60 °C, and a car in the sun gets that hot.

### Magnets

The glue holds a 6 mm magnet in a printed pocket. The pocket is tight, so the glue only stops the magnet from coming out. The steel bearings pull on the wheel magnet when the shaft goes in.

| Choice | Look for on the label | Examples | Cure |
| --- | --- | --- | --- |
| 1. Superglue gel | "Gel", cyanoacrylate | Loctite Super Glue Gel, Pattex Gel, Bison Super Glue Gel | 24 h |
| 2. Two-part epoxy | "Epoxy", 5 min or longer pot life | Any 2-part epoxy adhesive | As the label gives |

Use a gel, not thin superglue. Thin glue runs down the pocket wall and can glue the trigger journal into its socket.

Check: after the cure, the magnet does not move when you push it with a screwdriver.

### Cable tunnel putty

Use the putty only if the O-rings on the USB cable do not seal. Pull the rings out, and fill the first 10 mm of the tunnel from the chamber end. You cannot remove the putty later. It must meet these needs:

- It is a paste that does not flow. The tunnel is level when the half lies flat, so a liquid runs out.
- It cures through 10 mm in hours.
- It bonds to PETG and to the cable jacket, and it is waterproof.

| Choice | Look for on the label | Examples | Cure |
| --- | --- | --- | --- |
| 1. Two-part epoxy putty | "Epoxy putty", knead the two parts | Milliput Standard, Loctite Epoxy Putty, J-B Weld WaterWeld, Pattex Repair Express | 1 h to 4 h, as the label gives |
| 2. Neutral-cure silicone sealant | "Neutral", "neutral cure" | Any neutral-cure sanitary silicone | About 4 days through 10 mm |

Do not use:

- Liquid epoxy. It runs out of the tunnel.
- Acetoxy silicone. It smells of vinegar, and its acid corrodes copper wire.
- Expanding foam. It is not waterproof.

Check: after the cure, the cable does not move when you pull it gently from the chamber end.
