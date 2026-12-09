# RC remote

A weatherproof pistol-grip remote with a steering wheel and a throttle trigger.
It has no radio and no battery. A USB-C cable connects it to a computer or an Android phone.
The app on that device controls the vehicle.

Code defines each part of the design. `make` builds all outputs into `build/`.

## Design decisions

| Topic | Decision |
| --- | --- |
| Controls | Steering wheel, throttle trigger, 4 push buttons: brake, toggle side, spare 1, spare 2 |
| Sensors | One AS5600 magnetic angle sensor for the wheel and one for the trigger |
| Return to center | A spring returns the wheel to center and the trigger to neutral |
| Sealing | IP65. Each magnet turns outside a closed wall, and its sensor sits inside the wall |
| USB connector | Standard USB-C receptacle in a recess at the bottom of the grip, potted from behind |
| USB protocol | Composite device: HID gamepad for the controls, serial port for the status LED and calibration |
| Electronics | Seeed XIAO RP2040 dev board inside the grip. A custom PCB comes later |
| Status LED | The RGB LED on the dev board, seen through a thin wall |
| Housing | FDM print in PETG, 0.4 mm nozzle. ASA is optional |
| Hosts | Windows, macOS, Linux, Android. iOS is not a target |

The mechanical design is in [docs/mechanical.md](docs/mechanical.md).

## Layout

| Folder | Content | Tool | Command |
| --- | --- | --- | --- |
| `components/` | The component list with the dimensions that the CAD uses | TOML | |
| `components/` | The cart file and the cart link for DigiKey | Python | `make cart` |
| `cad/` | The housing, the wheel, and the trigger | build123d | `make cad` |
| `electrical/` | The wiring between the dev board, the sensors, and the buttons | WireViz | `make harness` |
| `firmware/` | The firmware for the RP2040 | Rust, Embassy | `make firmware` |

`make cad` writes STEP and STL files to `build/cad/`.
`make harness` writes the wiring diagram and its BOM to `build/electrical/`.

## Not done

- The CAD geometry is a placeholder made of boxes and cylinders. It has no ergonomic shape.
- The housing has no split line, no gasket groove, and no screw bosses.
- The wheel has no shaft, no bearing seats, and no spring. The trigger has no pivot and no spring.
- The component list has no springs, no screws, and no gasket.
- The firmware does not read the sensors or the buttons.

## License

Copyright (c) 2026 Joosep Simm.

- The firmware in `firmware/` and the cart script in `components/` use the MIT license. See [LICENSE-MIT](LICENSE-MIT).
- The hardware design in `cad/`, `electrical/`, `components/components.toml`, and `docs/` uses the CERN Open Hardware Licence Version 2 - Permissive. See [LICENSE-CERN-OHL-P](LICENSE-CERN-OHL-P).
