# Assembly

The pictures come from the CAD (`make render`). The earlier parts are pale. The new parts are in colour, out of their place. An arrow shows the way in.
[mechanical.md](mechanical.md) describes the parts. `electrical/harness.yml` gives the wires and the pins.

⚠ marks a check that you must not skip.

## Tools and materials

| Tool or material | For |
| --- | --- |
| Soldering iron, insert tip and fine tip | Heat-set inserts, wires |
| Hex key 2.5 mm and 2 mm | Housing screws, ring screws |
| Calipers, side cutter, small file | Spring legs, cable lengths |
| Vise, or hammer and flat punch | Dowel pin |
| Printed tube spanners, 16.2 mm inside, 18.0 mm outside, 3 mm slot: 30 mm long and 14 mm long | Button nuts |
| Thin strong thread, for example 0.3 mm braided line | Wheel spring |
| Magnet glue, cord glue, non-sag two-part potting, heat-shrink 1.5 mm and 8 mm | |
| Computer with `picotool` | Firmware |

## A. On the bench, before you start

| | Do | Check |
| --- | --- | --- |
| A1 | Remove the supports from the cup, the screw wells, the USB recess, and the seam wall. | No strings or blobs in the gasket groove. |
| A2 | Sand the bearing shoulder in the cup flat. | A bearing slides in by hand and lies flat. |
| A3 | Cut the wheel spring legs to 18.5 mm and the trigger spring legs to 14.5 mm, from the coil. File the burrs off. | |
| A4 | Glue a magnet into the end of the wheel shaft and into the journal of the trigger. Let the glue cure fully. | ⚠ The magnet does not stand out of the end face. |
| A5 | Lay the cord in the groove of the right half, and cut it where the ends meet. Glue the ends together and let the glue cure. | The joint holds a gentle pull. |
| A6 | Flash the firmware into the dev board: hold BOOT while you connect it. | ⚠ `picotool reboot -f -u` restarts the board into boot mode. After you close the housing, this is the only way to flash. |

## B. Inserts

### 1

![Head inserts](images/assembly/01_head_inserts.png)

6 × M3 insert into the seam face of the right half. Each insert is flush with the face.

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
4. Feed the pigtail up through the recess, the chamber, and the tunnel. Seat the flange in the recess and the nut in its hex pocket.
5. Cut the pigtail 45 mm past the tunnel. Strip 3 mm of the red, white, blue, and black wire.
6. Fill the first 10 mm of the tunnel from the chamber end with potting (grey).

⚠ Keep the half flat for the full cure, about 24 h. Do D in this time.

## D. On the bench: wires to the dev board

Make every solder joint outside the housing.

| | Do | Check |
| --- | --- | --- |
| D1 | Cut the Grove cables to 60 mm (steering) and 70 mm (throttle). Cut the button pairs to 100 mm (brake), 80 mm (toggle side), and 40 mm (spare). Strip 3 mm. | |
| D2 | Join the 5 ground wires in one splice with one lead to GND. | |
| D3 | Solder each wire to its pad on the bottom face, as `electrical/harness.yml` gives. Lead the wires of D0, D6, and D7 towards the middle. | ⚠ No solder past the D0–D6 edge. The 2.5 mm at each end of the board stay flat. |
| D4 | Plug the Grove cables into the sensor boards. Connect the dev board to the computer. | Both sensors answer. Each button input reads a press when you touch its two wires together. |

## E. Right half

Lay the right half on its outer side. Keep it flat until the halves are closed.

### 5

![Sensor boards](images/assembly/05_sensors.png)

1. Trigger sensor board first: put it in 47 mm behind its bay, chip to the trigger, and slide it forward to the wall.
2. Wheel sensor board: put it in flat 23 mm behind its seat, chip to the cup, and slide it forward to the end of the pocket.

### 6

![Toggle side button and trigger](images/assembly/06_trigger.png)

1. Toggle side button: put the nut on the pair, then pass the pair out through the hole. Put the O-ring on. Solder the pair outside. Push the button in, flat to the left. Tighten the nut with the 30 mm spanner.
2. Trigger: put the spring in the pocket. Press the legs together into the window of the hub. Put the journal into the socket.

⚠ The trigger turns freely, and each spring leg lies on its lug.

## F. Left half: buttons

Lay the left half beside the right half, with the two top edges together. The spare pair is only long enough in this position.

### 7

![Left half buttons](images/assembly/07_left_buttons.png)

1. Brake button in the back hole: as in step 6, with the 30 mm spanner.
2. Spare button in the top hole: as in step 6, with the 14 mm spanner. Bring the nut on from no deeper than 14 mm below the panel.

## G. Electronics

### 8

![Dev board and USB plug](images/assembly/08_dev_board.png)

1. Cut the pigtail of the 90° plug to 60 mm. Slide the 8 mm sleeve onto the jack pigtail.
2. ⚠ Measure the pin colour of each plug wire. The colours are not a standard.
3. Solder VBUS, D-, D+, and GND, with the joints 5 mm apart. Shrink the sleeve. The joint is 18 mm or shorter.
4. Plug into the dev board, with the cable towards the left half.
5. Put the dev board straight down onto its two ledges, USB socket to the rear.
6. Lay the bundles below the dev board, and the spare pair to its edge.

Test with a USB-C cable in the jack:

- The LED lights, each button reads a press, and the trigger angle changes over the full travel.
- Lay the right half on two blocks. Turn the wheel shaft in the cup from below. The wheel angle changes.
- Both sensor status values show a good magnet.

Disconnect the cable.

## H. Close the housing

### 9

![Cord](images/assembly/09_cord.png)

Press the cord into the groove, with the glue joint on a straight section. Push the brake pair, the spare pair, and the USB cable down below the dev board.

⚠ No wire lies on the cord or on the seam face.

### 10

![Close the halves](images/assembly/10_close.png)

Turn the left half over on the top edge. Lower it straight down: the pin goes into the trigger 11 mm before the halves meet. Press the last millimetre while you move the trigger gently.

⚠ Keep the trigger at rest. The seam is closed all round.

### 11

![Head screws](images/assembly/11_head_screws.png)

6 × M3 cap screw from the left side, crosswise, a little at a time. 2.5 mm hex key.

### 12

![Grip screws](images/assembly/12_grip_screws.png)

3 × M3 cap screw from the right side. Then pull and push the trigger: it returns from each end stop.

## I. Wheel

Keep the right side up, so that the bearings stay in the cup.

### 13

![Bearings](images/assembly/13_bearings.png)

2 × bearing into the cup.

### 14

![Wheel spring](images/assembly/14_wheel_spring.png)

1. Tie the two spring legs together with the thread, 15.5 mm from the coil. The legs are then about 16.5 mm apart.
2. Slide the spring down the shaft to the hub, with the legs between the two prongs.

### 15

![Ring halves](images/assembly/15_ring.png)

1. Hold the upper ring half 2.5 mm off the axis, posts towards the legs. Slide it along the shaft past the collar, then 2.5 mm to the axis.
2. Put the lower ring half on in the same way from the opposite side.
3. Cut the thread and pull it out.

⚠ Each leg lies on one post and one prong. The wheel springs back to the centre.

### 16

![Wheel into the bearings](images/assembly/16_wheel.png)

Hold the ring halves together. Push the shaft into the bearings until the ring lies on the housing. The 4 holes in the web are above the 4 inserts.

### 17

![Ring screws](images/assembly/17_ring_screws.png)

4 × M3 countersunk screw through the web. 2 mm hex key. The wheel turns 35° to each side and returns to the centre.

## J. Calibrate

1. Connect the remote. Both sensor status values show a good magnet.
2. Record the wheel angle at the centre and at each end stop, through the serial port.
3. Record the trigger angle at rest, at full pull, and at full push.
4. Check each button, the LED, the wheel, and the trigger in the app.
