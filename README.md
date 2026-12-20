# RC remote

A pistol-grip remote prototype with a steering wheel and a throttle trigger.
It has no radio and no battery. A USB-C cable connects it to a computer or an Android phone.
The app on that device controls the vehicle.

Code defines each part of the design. `make` builds the CAD files and the wiring diagram into `build/`, and the firmware into `firmware/target/`.

![The remote from the front right](docs/images/view_iso_front_right.png)

![Exploded view](docs/images/exploded.png)

`make render` writes these images and more to `build/cad/`.

## Design decisions

| Topic | Decision |
| --- | --- |
| Controls | Steering wheel, throttle trigger and two rear buttons for brake and flip side |
| Sensors | One AS5600 magnetic angle sensor for the wheel and one for the trigger |
| Return to center | A catalog torsion spring returns the wheel to center, and one returns the trigger to neutral |
| Sealing | IP65 is a design target for the head. Ingress protection is untested. The recessed USB-C port faces down and can get wet. Dry the port before you connect a cable. Each magnet turns outside a closed wall, and its sensor sits inside the wall. All electronics are in the head |
| USB connector | Small USB-C panel jack with a wire pigtail, spliced to a 90 degree USB-C plug in the dev board. The jack sits in a recess at the bottom of the grip. The chamber behind it can get wet. Potting fills the tunnel around and between the individual wires |
| USB protocol | Composite device: HID gamepad for the controls, serial echo for bench testing |
| Electronics | Seeed XIAO RP2040 dev board inside the head. A custom PCB comes later |
| Status LED | The RGB LED on the dev board, seen through a thin wall |
| Housing | FDM print in PETG, 0.4 mm nozzle. ASA is optional. Two halves with 9 screws, and no screw under the fingers |
| Hosts | Windows, macOS, Linux, Android. iOS is not a target |

See the [mechanical design](docs/mechanical.md) and [spring procurement options](docs/mechanical.md#spring-procurement).

## Layout

| Folder | Content | Tool | Command |
| --- | --- | --- | --- |
| `components/` | The component list with the dimensions that the CAD uses | TOML | |
| `components/` | The cart file and the cart link for DigiKey | Python | `make cart` |
| `cad/` | The printed parts and the models of the purchased parts | build123d | `make cad` |
| `cad/` | The design rule check of the assembly | build123d | `make check` |
| `cad/` | The images of the assembly | NumPy, Pillow | `make render` |
| `electrical/` | The wiring between the dev board, the sensors, and the buttons | WireViz | `make harness` |
| `firmware/` | The firmware for the RP2040 | Rust, Embassy | `make firmware` |

`make cad` writes STEP and STL files to `build/cad/`.
`make check` tests the assembly against the rules in [docs/mechanical.md](docs/mechanical.md).
`make render` writes views, sections, and an exploded view to `build/cad/`.
`make harness` writes the wiring diagram and its BOM to `build/electrical/`.

## Button mapping and recovery

| Rear button | XIAO pin | HID button |
| --- | --- | --- |
| Brake (left) | D0 / GP26 | 1 |
| Flip side (right) | D1 / GP27 | 2 |

Hold both rear buttons while connecting USB for one second to enter the RP2040 bootloader. This shortcut requires working firmware. Test it before closing the housing as described in the [assembly guide](docs/assembly.md).

## Not done

- No part is printed. The fits, the supports, and the seal are not tested.
- Some component dimensions are estimates. See the open points in [docs/mechanical.md](docs/mechanical.md).
- Sensor reads, calibration and LED control are pending. Both axes stay neutral.

## License

Copyright (c) 2026 Joosep Simm.

- The firmware in `firmware/` and the cart script in `components/` use the MIT license. See [LICENSE-MIT](LICENSE-MIT).
- The hardware design in `cad/`, `electrical/`, `components/components.toml`, and `docs/` uses the CERN Open Hardware Licence Version 2 - Permissive. See [LICENSE-CERN-OHL-P](LICENSE-CERN-OHL-P).
