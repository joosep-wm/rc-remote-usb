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
| Seeed 110990027, five double-ended 20 cm Grove cables | 1 pack | [DigiKey 1597-1089-ND](https://www.digikey.ee/en/products/detail/seeed-technology-co-ltd/110990027/5482567) or [Lemona Estonia](https://www.lemona.ee/search.html?query=grove+cable) |
| Neodymium disc magnet 6 x 2.5 mm, diametric | 2 | [DigiKey 469-1075-ND](https://www.digikey.com/en/products/result?keywords=469-1075-ND) |
| Same Sky PB2 push button, IP67, with nut and O-ring | 2 | [DigiKey 2223-PB2-M-BK-R-67-ND](https://www.digikey.com/en/products/result?keywords=2223-PB2-M-BK-R-67-ND) |
| Adafruit 6153 USB-C panel jack | 1 | [DigiKey 1528-6153-ND](https://www.digikey.com/en/products/result?keywords=1528-6153-ND) |
| 90° USB-C plug with a 4-wire pigtail, cable out of the side | 1 | [SpeedyFPV four-wire data plug](https://speedyfpv.com/products/3pcs-90-degree-usb-type-c-male-plug-breakout-cable-4-pin) or [DigiKey donor cable](https://www.digikey.com/en/products/detail/my-cable-mart/FE-USB-C90A-01/24387313). Check fit below |
| E-Z LOK TH-M30-SV M3 heat-set insert | 13 | [DigiKey 5519-TH-M30-SV-ND](https://www.digikey.com/en/products/result?keywords=5519-TH-M30-SV-ND) |
| Wheel spring Gutekunst T-18584R | 1 | [federnshop.com](https://www.federnshop.com/en/products/torsion_springs/t-18584r.html) |
| Trigger spring Gutekunst T-18459R | 1 | [federnshop.com](https://www.federnshop.com/en/products/torsion_springs/t-18459r.html) |
| S6800ZZ stainless bearing, 10 x 19 x 5 mm | 2 | Generic |
| M3 x 10 cap screw, ISO 4762, A2 | 9 | Generic |
| M3 x 8 countersunk screw, ISO 10642, A2 | 4 | Generic |
| Dowel pin 3 x 16 mm, ISO 2338, stainless | 1 | Generic |
| Silicone O-ring 94 x 2 mm, 60 to 70 Shore A | 1 | [Joint Direct JT-94x2](https://www.jointdirect.fr/joints-toriques/94x2) or [O-ring Stocks ORS15160](https://www.o-ring-stocks.eu/es/junta-torica-94x2-silicona-vmq-mvq-fda-ec19352004-70-shore-a-rojo-ors15160). Choose VMQ silicone, 94 mm inside diameter and 2 mm cross-section |
| Flexible insulated wire for the buttons | 1 m | Use offcuts from the Grove pack or [26 AWG silicone wire](https://www.digikey.ee/en/products/detail/adafruit-industries-llc/1881/10670002) |

**Sensor leads.** Allow for separate cables. The [package list](https://thepihut.com/products/grove-12-bit-magnetic-rotary-position-sensor-encoder-as5600) lists only the sensor. One 20 cm cable with a Grove plug on each end supplies both leads. Skip the pack if you already have both leads and some flexible wire.

**Button wire.** 26 AWG describes the thickness of the copper conductor. Stranded copper bends easily, and silicone is its flexible insulating jacket. For the lowest cost, cut the plugs off two additional Grove cables and separate out the wires. Keep black for ground and mark both ends of each signal wire.

**USB plug fit.** The 6153 provides the socket in the grip. The XIAO also has a socket, so the other end of the internal harness needs a male USB-C data plug with four wires for power, ground and USB data. The DigiKey option is a complete USB-A to angled USB-C cable. Keep the angled end and cut off the USB-A end after testing. Both links are candidates. Check that the cable exits sideways toward the left half and that the moulding fits the modeled space (12 mm beyond the socket face, 12.4 mm wide, 6.5 mm thick). Dry-fit with the board seated before cutting or potting.

For small company orders and an optional second wheel spring, see [spring procurement](mechanical.md#spring-procurement).

## Materials

See [adhesives and potting](#adhesives-and-potting) for the material tests.

| Material | Use | Example |
| --- | --- | --- |
| Superglue gel, or two-part epoxy | The two magnets | Any superglue gel |
| Waterproof two-part potting compound | USB wire tunnel | [Westbalt Estonia, ZAL-EP-041, 100 g](https://westbalt.ee/?product=thermal-compound-20g). Test adhesion and leakage on the tunnel print first |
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
| One 3D-printed tube spanner: 16.2 mm inside, 18.0 mm outside, a 3 mm slot along the side, 30 mm long | The button nuts. The slot lets the tube go on over the wires |
| Multimeter and USB data cable | Check wiring and test USB before closing |
| PC with `picotool` | The firmware |

## A. On the bench, before you start

![A1 to A5. Remove support, check the bearing ledge, trim the spring legs, seat the magnets and enter boot mode.](images/assembly/preparation.svg)

### A1. Clear the printed supports

The views below show the finished prints after support removal. Identify the **right half** by the large circular bearing cup near the top. The **left half** has six deep screw wells around the head.

![CAD views of both housing exteriors and the right interior. Orange circles mark screw wells. Blue circles mark the bearing cup and USB recess. Green traces the gasket groove.](images/assembly/a1_supports.png)

- **Outside the right half** — Clear the large bearing cup (blue) and the three screw wells in the grip (orange).
- **Outside the left half** — Clear the six screw wells around the head (orange).
- **Inside** — Clear both halves of the USB recess at the foot of the grip (blue). Follow the green loop around the right half. This is the gasket groove. Remove support from under the surrounding ledge and clear any loose strands from the groove. Keep the raised wall and its flat sealing surface intact.

### A2. Check the bearing shoulder

Look straight into the large cup circled in A1. The orange ledge below supports the outer edge of the first bearing. The shaft and magnet extend into the deeper central well.

![Close-up of the actual wheel cup from the front and at an angle. Orange marks the bearing shoulder.](images/assembly/a2_shoulder.png)

Try one bearing by hand. It should sit flat without rocking. If it rocks on a raised support mark, remove just that mark with fine abrasive and try again. Leave the central well and the narrow drain slot at the bottom untouched. Remove the bearing until step 15.

### A3. Trim both spring legs

Measure each straight leg from where it leaves the coil, as shown in the overview. Trim both legs of the thicker wheel spring (1.0 mm wire) to 18.5 mm. Trim both legs of the trigger spring (0.8 mm wire) to 14.5 mm. File the burrs off.

### A4. Glue a magnet into each pivot

Turn the wheel over so the shaft points toward you. Turn the trigger so you see the round pivot on the side opposite the spring pocket. The left column shows the empty pockets circled in blue. The purple discs on the right show the finished fit.

![CAD views before and after fitting the two magnets. One goes in the end of the wheel shaft, the other in the trigger pivot.](images/assembly/a4_magnets.png)

Put a small drop of [magnet glue](#magnets) in each pocket and press in one magnet. Wipe away excess glue. Allow the full cure time specified for the adhesive.

⚠ Sight across each end face from the side. The magnet must sit flush with the surrounding plastic. A proud magnet can scrape the sensor wall.

### A5. Flash the XIAO

Hold BOOT on the XIAO, connect its USB socket directly to the PC, then release BOOT. From `firmware/`, run `cargo run --release` with `picotool` installed. Check that the gamepad and serial port appear on a normal boot. Test the recovery buttons in step 10 before closing.

## B. Inserts

Set the soldering iron with the M3 insert tip to about 240 °C. Put each insert on its hole, and press it straight down slowly with the iron. Stop when the insert is flush with the face, and hold it still for 5 s.

### 1. Fit the six head inserts

![Head inserts](images/assembly/01_head_inserts.png)

6 × M3 insert into the seam face of the right half.

### 2. Fit the four wheel ring inserts

![Ring inserts](images/assembly/02_ring_inserts.png)

4 × M3 insert into the wheel side of the right half.

### 3. Fit the three grip inserts

![Grip inserts](images/assembly/03_grip_inserts.png)

3 × M3 insert into the seam face of the left half.

## C. Left half: pin and USB jack

### 4. Install the trigger pin and USB jack

![Pin and USB jack](images/assembly/04_pin_and_jack.png)

1. Press the dowel pin into the left half. Support the half under the hole. The pin stands 4.8 mm out of the sleeve.
2. Dry-fit the jack and your host cable in the recess. The jack’s **flange** is the fixed lip around the USB socket. The **hex nut** is the loose six-sided nut on the jack’s threaded barrel. Remove the cap and tether.
3. Identify the wires by continuity with the power disconnected. Cut off the white six-pin JST plug at the end of the wires. It cannot pass through the 7 × 6 mm tunnel. A larger tunnel would still require a matching six-pin socket and an adapter to USB-C, plus room for them in the head.
4. The jack has a 5.1 kΩ resistor from each configuration pin (CC1 and CC2) to ground. These tell a USB-C host that a device is attached. Trim the green and yellow leads inside the grip and insulate each separately. Route red, white, blue and black through the tunnel. [Adafruit pinout](https://www.adafruit.com/product/6153)
5. Screw the hex nut onto the jack until the gap between its underside and the flange is 4.0–4.3 mm. Measure between the two faces that will touch the printed panel.

![Section through the grip. The printed panel fits between the hex nut inside and the flange below.](images/assembly/jack.svg)

6. Lay the threaded barrel into the open half of the grip. The socket faces the bottom of the handle. Slide the printed 4 mm panel into the gap. Turn the nut until its flats line up with the six-sided pocket inside the grip. The flange sits in the round recess outside. Dry-close both halves and check the plug seats fully. The second half captures the nut.
7. Reopen the housing. Check wire reach, then [pot and leak-test the tunnel](#wire-tunnel). The black cylinder in the first drawing represents cured compound. Leave 45 mm of wire past the tunnel for the splice and strip 3 mm from each end.

## D. On the bench: wires to the dev board

Make the solder joints with the XIAO outside the housing and USB disconnected. Follow the **pad labels** on the XIAO. The numbers 1–8 in the drawing identify diagram connections. If wire colours differ, trace each signal before soldering.

![D1 cut lengths, D2 ground splice, D3 XIAO pads and D4 sensor and button checks. The lower row shows the separate USB splice.](images/assembly/harness.png)

[Open the full-size wiring diagram](images/assembly/harness.png)

| | Do | Check |
| --- | --- | --- |
| D1 | Measure from opposite plugs of one Grove cable. Keep 60 mm of wire for steering and 70 mm for throttle. Cut the button pairs to 100 mm (brake) and 80 mm (flip side). Strip 3 mm. | Check the leads reach the board with the halves open. |
| D2 | Join the two sensor grounds and two button grounds to one short lead. Insulate the splice with heat-shrink. | Check continuity from each ground to the common lead. |
| D3 | Solder each wire to its pad on the bottom face, as `electrical/harness.yml` gives. Lead the wires of D0, D6, and D7 towards the middle. | ⚠ No solder past the D0–D6 edge. The 2.5 mm at each end of the board stay flat. |
| D4 | Plug the Grove cables into the sensor boards. Connect the dev board to the PC. | Touch the two loose wires of each button pair together in turn. Check gamepad buttons 1 and 2. Disconnect USB before soldering the buttons. Sensor support is pending. |

## E. Right half

Lay the right half on its outer side. Keep it flat until the halves are closed.

### 5. Slide the sensors into their seats

![Sensor boards](images/assembly/05_sensors.png)

Find the small black AS5600 chip on the face opposite the white Grove connector. It must face the magnet through the thin plastic wall. With the right shell resting on its outside, the chips face opposite ways.

1. **Trigger first, black chip facing up toward you.** Lower the board 47 mm behind the trigger seat, then slide it forward under the sloped guides until the chip is behind the trigger pivot.
2. **Wheel second, black chip facing down toward the bench.** Lower it flat 23 mm behind its seat and slide it forward under the shelf until it stops behind the bearing cup.

The sloped guides hold the trigger board. The wheel board rests on two posts with its front edge under the shelf. When you close the shell, printed tabs on the left half keep both boards from sliding back. Leave the mounting holes empty. Keep the half flat until step 12.

### 6. Wire and secure the flip side button

![Flip side button](images/assembly/06_toggle_button.png)

1. Put the nut onto the flip side pair. The nut must be on the pair before you solder.
2. Pass the free ends of the pair out through the button hole.
3. Put the O-ring onto the button, against the bezel. Solder the pair to the button, outside the housing.
4. Push the button into the hole, flat to the left. Pull the pair back inside.
5. Slide the nut along the pair onto the button. Tighten it with the 30 mm spanner, put on over the wires through its slot.

### 7. Seat the trigger spring and pivot

![Trigger](images/assembly/07_trigger.png)

The green sensor boards stay in their seats. Only the red trigger, its magnet and spring move into place.

1. Put the trigger spring into the pocket of the trigger.
2. Press the two legs together and put them into the window of the hub.
3. Lower the round pivot with its magnet into the matching socket in the right half.

### 8. Check the trigger movement

![Trigger in place](images/assembly/08_trigger_done.png)

⚠ The trigger turns freely. Each spring leg lies on its lug, and the coil sits in the middle of the pocket.

## F. Left half – brake button

Lay the left half beside the right half, with the two top edges together.

### 9. Fit the brake button

![Brake button](images/assembly/09_left_buttons.png)

Fit the brake button in the rear hole as in step 6, with the 30 mm spanner.

## G. Electronics

The dev board connects to the USB jack through a short cable that you make. A 90° plug goes into the dev board. Its pigtail is soldered to the pigtail of the jack from step 4. The joint lies above the tunnel, in the space between the halves.

### 10. Splice the USB leads and seat the XIAO

![Dev board and USB plug](images/assembly/10_dev_board.png)

1. Cut the pigtail of the 90° plug to 60 mm. Strip 3 mm of each wire. Slide the 8 mm sleeve onto the pigtail of the jack and a 1.5 mm sleeve onto each plug wire.
2. ⚠ Find the pin of each plug wire and each jack wire with a multimeter: VBUS, D-, D+, and GND. Cheap pigtails often do not use the USB colours, so a red wire is maybe not VBUS. A wrong VBUS wire can damage the dev board.
3. Solder each plug wire to the jack wire of the same pin. On the jack, red is VBUS, white D-, blue D+, and black GND. Put the joints 5 mm apart, and cover each with 1.5 mm tubing.
4. Shrink the 8 mm sleeve over the 4 joints. The joint is 18 mm or shorter.
5. Plug into the dev board, with the cable towards the left half.
6. Put the dev board straight down onto its two ledges, USB socket to the rear. Lay the bundles below the dev board.

With the vehicle disconnected, test through the jack before closing.

1. Check for a VBUS-to-ground short with power off. Connect to a PC and check gamepad and serial enumeration with the external plug in each orientation.
2. Check brake and flip side individually and together. Verify releases too. Both axes currently report zero. Send a short string through the serial port and check the echo.
3. Unplug. Hold both rear buttons while reconnecting for one second. Verify the RP2040 boot drive appears. Reconnect with the buttons released and check normal operation. If firmware fails before reading the buttons, access to BOOT requires opening the housing.

Disconnect the cable. Leave the housing open for the first sensor tests until firmware can report both magnet states and raw angles.

## H. Close the housing

### 11. Fit the head seal

![O-ring](images/assembly/11_cord.png)

Stretch the O-ring evenly along the groove. Press it in first at the corners, then along the straight sections. Push the brake pair and the USB cable down below the dev board.

⚠ The O-ring lies in the whole groove with no twist. No wire lies on the O-ring or on the seam face.

### 12. Close the housing

![Close the halves](images/assembly/12_close.png)

Turn the left half over on the top edge. Lower it straight down: the pin goes into the trigger 11 mm before the halves meet. Press the last millimetre while you move the trigger gently.

⚠ Keep the trigger at rest. The seam is closed all round.

### 13. Tighten the head screws

![Head screws](images/assembly/13_head_screws.png)

6 × M3 x 10 cap screw from the left side, crosswise, a little at a time. 2.5 mm hex key.

### 14. Tighten the grip screws

![Grip screws](images/assembly/14_grip_screws.png)

3 × M3 x 10 cap screw from the right side. Then pull and push the trigger: it returns from each end stop.

## I. Wheel

Keep the right side up, so that the bearings stay in the cup.

### 15. Seat the two wheel bearings

![Bearings](images/assembly/15_bearings.png)

Seat one 10 × 19 × 5 mm bearing flat on the shoulder from A2. Place the second directly on top. The pair fills the 10 mm cup and supports the shaft at two points, reducing wheel tilt when you push sideways on the rim. Press on the outer race to seat each bearing. The top bearing should sit flush with the housing.

### 16. Tie the wheel spring legs together

![Tie the spring legs](images/assembly/16_tie_spring.png)

Tie the two legs of the wheel spring together with the thread (red), 15.5 mm from the coil. The legs are then about 16.5 mm apart, 2 mm closer than in their seat.

The thread keeps the legs inside the posts of the ring halves while the halves go on. Pliers cannot reach there.

### 17. Slide the spring over the wheel shaft

![Spring onto the shaft](images/assembly/17_wheel_spring.png)

Slide the tied spring down the shaft to the hub, with the legs between the two prongs.

### 18. Fit the retaining ring halves

![Ring halves](images/assembly/18_ring.png)

1. Hold the upper ring half 2.5 mm off the axis, posts towards the legs. Slide it along the shaft past the collar, then 2.5 mm to the axis.
2. Put the lower ring half on in the same way from the opposite side.

⚠ The posts are outside the legs and below the thread.

### 19. Cut and remove the temporary thread

![Cut the thread](images/assembly/19_cut_thread.png)

Hold both ring halves in place. Cut the red thread once and pull the entire loop out through the gap between the ring and the rim in the direction of the arrow.

⚠ Each leg lies on one post and one prong. The wheel springs back to the centre.

### 20. Insert the wheel shaft

![Wheel into the bearings](images/assembly/20_wheel.png)

Hold the ring halves together. Push the shaft into the bearings until the ring lies on the housing. Turn the wheel until the four access holes in its front face line up with the countersunk holes in the ring and the inserts in the housing.

### 21. Fasten the stationary ring

![Ring screws](images/assembly/21_ring_screws.png)

Pass each M3 × 8 countersunk screw through an access hole in the wheel face using a 2 mm hex key. The screw head passes completely through the wheel and seats in the retaining ring behind it. Tighten the four screws evenly into the housing inserts.

The ring stays fixed to the housing. It captures the collar on the shaft so the wheel cannot pull out. The shaft turns inside the bearings and the wheel face moves past the recessed screw heads.

⚠ Check that all four heads sit flush in the ring. Turn the wheel 35° each way and release it. It should return to centre without scraping.

## J. Planned calibration checks

These steps require future sensor, serial and LED support. Keep the vehicle disconnected.

1. Connect the remote to the PC. Both sensor status values show a good magnet.
2. Record the wheel angle at the centre and at each end stop, through the serial port.
3. Record the trigger angle at rest, at full pull, and at full push.
4. Check each button, the LED, the wheel, and the trigger in the app.

## Adhesives and potting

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

### Wire tunnel

Use a two-part waterproof compound that cures through 10 mm and adheres to both the printed plastic and the insulation. Test it with wire offcuts in `build/cad/tunnel_test.stl` first. Use the same print settings as the housing. Potting permanently captures the jack leads.

1. Clean and dry the bore and wires. Dry-fit the four wires with a little slack on the grip side.
2. Separate the wires and coat each one where it passes through the bore. Work compound between them and around the outside to fill the first 10 mm from the chamber. Keep the seam, gasket groove and jack clear.
3. Hold the wires still for the full cure specified by the maker. Flex the free ends gently and inspect for separation.
4. With the half unpowered and the jack dry, put dry tissue at the head end. Wet the chamber side of the seal and look for moisture on the tissue. Rework any leak and dry completely before wiring.
