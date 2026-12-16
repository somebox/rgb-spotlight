# RGB Spotlight

Status (2026-12-14): the first lamp is built and lit. The driver is released as v2.4, the LED board as v2.0, a second LED board for 3.5 mm LEDs (`led35`) as v1.0, and the sheet-metal housing in its eighth round. The first order, boards and housing for five lamps, arrived from JLC on 2026-12-03, and one driver and one LED board are being brought up (the review's [Bring-up](docs/reviews/2026-10-30-v2.md#bring-up-from-2026-12-06) section). Measured so far: at full white the lamp draws 0.41 A at 12.01 V, its controller included, and its LEDs run at 455 mA (red) and 423–427 mA (green, blue). The other figures on this page are calculated or simulated. Start with [HANDOVER.md](HANDOVER.md).

Chainable, addressable 3 x 3 W RGB spotlight for 12 V installations: three LEDs, red, green and blue, each behind its own lens, in a square aluminium housing with four barn doors, on a yoke. One lamp is one WS2811 pixel.

<p>
  <img src="media/photos/2026-12-14-lamp-1-lit.jpg" width="49%" alt="The first lamp held in a hand and lit, its four barn doors open, a red and a green lens glowing">
  <img src="media/photos/2026-12-14-lamp-1-beam.jpg" width="49%" alt="The lamp pointed at a white wall: a round white spot with a magenta edge on one side and a cyan edge on the other">
</p>

The first lamp (December 2026), and its beam on a wall: white where the three colours' spots overlap, with a magenta edge on one side and a cyan edge on the other. Its two boards are under [Photos](#photos). The other pictures on this page are drawn from the design files.

- **v1** (EasyEDA, one FR4 board) was built but never lit: the PT4115 stages were wired as the wrong kind of buck, and the 74HC04 was unpowered.
- **v2** is a KiCad restart with two boards, an aluminium LED board and an FR4 driver board, and a housing designed around them.

| Document | What's in it |
| --- | --- |
| [HANDOVER.md](HANDOVER.md) | how we got here, decisions, the work remaining |
| [DESIGN.md](DESIGN.md) | requirements, the v1 post-mortem, numbered decisions, circuit, thermal estimate, simulation (§2.7), open items |
| [LAYOUT.md](LAYOUT.md) | the PCBs: floor plans, rules, scripted copper and routing, outline presets, checks |
| [mech/housing/](mech/housing/README.md) | the housing: sheet-metal parts, bought fasteners, assembly order, the scripts that build it and the files to order it from |
| [PRODUCTION.md](PRODUCTION.md) | order files, order checklist (polarity!), harness and bring-up, costs, the orders so far |
| [production/orders/2026-11-16-v2-first/](production/orders/2026-11-16-v2-first/ORDER.md) | the first order: the versions it pins, the parts to buy besides, its events |
| [docs/reviews/](docs/reviews/) | pre-order failure review: findings, bench list, firmware duties, and the bring-up results |
| [docs/index.html](docs/index.html) | the project's front page: what the lamp is, where it stands, links. GitHub Pages serves `docs/` at <https://somebox.github.io/rgb-spotlight/> |
| [docs/assembly/](docs/assembly/index.html) | assembly guide (HTML, open in a browser): the finished lamp, every part numbered, tools, and 14 steps with pictures drawn from the design files. Written before any part arrived: nothing in it is tried on hardware yet |

## Photos

<p>
  <img src="media/bringup/2026-12-06-driver-v2.4-1-front.jpg" width="49%" alt="Driver v2.4, board 1: a green 50 mm disc with three inductors marked 680 around three white two-pin sockets, the WS2811 and the 74HC14 along the lower edge">
  <img src="media/bringup/2026-12-06-led-v2.0-1-front.jpg" width="49%" alt="LED board v2.0, board 1: a white aluminium disc in its panel's edge rails, a red, a green and a blue LED on a ring, six wire pads around the centre hole">
</p>

- **Left:** driver v2.4, board 1, as JLC assembled it (2026-12-06). The WS2811 (U1) and the 74HC14 (U6) sit along the lower edge. Each colour has its own PT4115 cell, with an inductor marked 680, a Schottky and a 0.22 Ω sense resistor, around the three LED sockets. J1 and J2 aren't fitted yet.
- **Right:** LED board v2.0, board 1, still in its panel's edge rails (serial 0005), with the red, green and blue LEDs on their ring and the six wire pads around the centre hole (2026-12-06).
- The bring-up probe maps are drawn on these photos: the driver's [power](media/bringup/2026-12-06-driver-v2.4-1-map-power.jpg) and [signal](media/bringup/2026-12-06-driver-v2.4-1-map-signals.jpg) points, its [back with J1 and J2](media/bringup/driver-v2.4-map-back-j1-j2.jpg), and the [LED board's](media/bringup/2026-12-06-led-v2.0-1-map-step2.jpg).

## What it does

A high-power, addressable RGB pixel for spotlights and creative lighting. It speaks the WS2811 protocol: 12 V and one data wire come in, and both go on to the next lamp.

![The lamp from the front, with the doors opened outwards, drawn from the design files](docs/assembly/img/lamp-front.webp)

The three colours are not mixed inside the lamp. Each LED has its own lens, 12 mm off the lamp's axis, and the colours meet on the wall. Where a door's edge cuts the beam, each colour is cut at a slightly different place, which leaves three colour bands along the shadow. That is the effect the design is after (DESIGN D8, D21–D23). The first lamp's beam shows the colours parting at its edge (the photo at the top); the bands along a door's shadow aren't recorded yet.

- **Optics:** three 20 mm PMMA TIR lenses, 30°, one over each LED.
  - They sit in one printed carrier (MJF PA12), and the hood clamps them by their flanges.
  - Four barn doors on the hood shape the beam, one pair at a time (D21, D22).
  - To compare, lenses of 15° and 45° and with beaded and frosted faces are ordered too, and two taller carriers to try the focus (D27).
- **Housing** ([mech/housing/](mech/housing/README.md)): sheet aluminium from JLCCNC, black powder coat.
  - A 65 mm square shell with vent slots, a back cap, an 84 mm square hood, and a yoke with two knobs.
  - About 94 mm long, 130 with the doors standing; about 0.38 kg (estimated).
  - The cap's back has two cut-outs for the connectors and four M3 threads for a box with a controller and a power supply (D31).
  - The yoke's base has one hole for a ¼ inch screw and two for M4.
- **Cooling:** passive. The LED board lies on a 3 mm aluminium plate. Behind it, eight spacers and four fins on three tie rods take the LEDs' heat to the air that passes the shell's slots.
- **LED board** (aluminium, 1 layer, 50 mm):
  - three XINGLIGHT HD2525 3 W LEDs (R/G/B), spread on a 12 mm-radius ring;
  - each LED on its own heat-spreading copper island;
  - six wire pads around a centre hole for the harness;
  - turned 45° in the housing, so each LED has its own height and its own place from left to right (D23).
- **Driver board** (FR4, 2 layers, 50 mm), on polyamide standoffs behind the fins, about 54 mm behind the LED board:
  - WS2811 pixel controller;
  - three PT4115 constant-current bucks (455 mA each);
  - level shifter on DIN, with a clamp for a feed voltage on the data pin (D28, D29, D34); Schmitt inverter for the PWM polarity;
  - 78L05 logic rail; TVS on the 12 V input.
- **Harness:** three wire pairs from the LED board through the 12 mm bore down the middle of the plate, spacers and fins, each on its own JST XH 2-pin plug (D33).
- **`led35`:** the LED board with pads for 3.5 mm LEDs, bought bare to try other colours on (D35).

![The lamp cut through the middle, without doors and yoke](docs/assembly/img/lamp-section.webp)

The numbers are the assembly guide's part numbers: shell 1, cap 2, hood 3, plate 6, fins 7, spacers 8, carrier 9, LED board 10, driver 11, lenses 12, LED leads 13, tie studs 15, standoffs 18.

![LED board v2.0 and driver board v2.4](docs/previews/v2-boards.png)

The LED board is drawn with a green mask; the ordered ones are white.

## Electrical specs

- **Supply:** 12 V (the PT4115 regulates down to about 6 V at the end of a chain)
- **Data:** WS2811 protocol, 800 kHz, single wire; 3.3 V or 5 V at DIN
- **LED current:** about 455 mA per channel (`I = 0.1 V / 0.22 Ω`); LEDs rated 1 A / 3 W. Measured on the first lamp: 455 mA red, 423–427 mA green and blue, inside the design's 422–476 mA (2026-12-13)
- **Full white:** 5.0 W, 0.42 A at 12 V per light (simulated, DESIGN.md §2.7); drivers about 80 % efficient. Measured on the first lamp: 0.41 A at 12.01 V with its controller (2026-12-13)
- **Chaining:** JST XH connectors (3 A) pass 12 V/GND through: up to 5 lights per 12 V feed, 2.2–2.6 A, with a 3 A fuse at the supply end (DESIGN.md §2.4, D14, D15). Use a 36 W supply for 4 lights and 60 W for 5, and add a feed per group after that.
- **Heat:** about 2.7 W in the LED board, which goes into the housing's heat plate and fins. About 0.9 W in the driver, mostly in the three Schottky diodes. See DESIGN.md §2.6–2.7. After over an hour at full white on the first lamp, the driver board was about 40 °C and its inductors a bit over 50 °C, and the LEDs and the one aluminium panel under them were cool to the touch (2026-12-13; room temperature and the diodes not yet read).
- **Dimming:** brightness follows the 8-bit level within 5 % above 20 % and within 20 % down to 5 %. The lowest few levels are unreliable (DESIGN.md §2.7).
- **12 V on the data pin** (a mis-crimped cable, or the plug mated at an angle; review R6), simulated with up to 15 V there (D28, D29, `sim/results/data_cable.txt`). On the bench list.
  - With the light powered as well: the 5 V rail stays at 5.0 V and the level shifter's input at 5.43 V or less.
  - With the 12 V and data wires swapped, the light has no feed and the data pin alone holds the 5 V rail up: 2.9–3.5 V with 12 V on the pin, 3.7–4.4 V with 15 V. The level shifter's input stays at 4.84 V or less.
- **Firmware:** the first lamp runs from an ESP32-S3 with ESPHome's `esp32_rmt_led_strip` and its built-in `chipset: WS2811` timing (`firmware/spotlight.yaml` in the esp32-s3-ha-node project), where the review expected ESPHome's timing to need setting by hand. FastLED's `WS2811` (800 kHz) fits the WS2811's timing too, not yet tried on a lamp. WLED hasn't been checked.

## Connections

| Connector | Where | Pins |
| --- | --- | --- |
| J1 IN | driver, back (JST XH 3, vertical) | 1 `12V`, 2 `DATA`, 3 `GND` |
| J2 OUT | driver, back (JST XH 3, vertical) | 1 `12V`, 2 `DATA`, 3 `GND` |
| J3 / J4 / J5 LED | driver, front (JST XH 2, vertical): red, green, blue | 1 `+`, 2 `-` |
| TP1–TP6 | LED board, around the centre hole | `R+` `R-` `G+` `G-` `B+` `B-`; solder the wires here, a pair to each socket |

J1 and J2 share one pin order, so chain with pin-1-to-pin-1 cables. v1 had J2 mirrored. In the housing, both are reached through the cap's cut-outs.

1. Connect the controller's data to J1 pin 2 of the first light, and +12 V / GND to pins 1 / 3. Keep controller and power grounds common.
2. Chain J2 of one light to J1 of the next.
3. Twist each colour's LED pair in the harness.

## Project layout

- `boards/led/`, `boards/driver/`: KiCad 10 projects. Schematics come from `scripts/sch_led.py` / `scripts/sch_driver.py`; boards from `scripts/make_led_pcb.sh` / `scripts/make_driver_pcb.sh`.
- `boards/led35/`: the LED board with pads for 3.5 mm LEDs (DESIGN D35), bought bare; `scripts/sch_led.py led35` and `scripts/make_led_pcb.sh led35`.
- `lib/`: project symbols, footprints and 3D models (`scripts/make_lib.py`).
- `scripts/`: generators and checks (`netcheck.py`, `ratsnest.py`, `make_previews.sh`, `make_fab.sh`); `pcbkit.toml` sets up pcb-kit's release and production record. The shared parts (schematic builder, silkscreen placer, DRC/ERC/board checks, previews, JLC fab files, ngspice runner) come from [pcb-kit](https://github.com/somebox/pcb-kit): `uv tool install -e ~/src/pcb-kit && pcbkit link`.
- `mech/housing/`: the housing as CadQuery scripts (`sheet.py`, then `round2.py` to `round8.py`, each changing the round before), its checks, and the STEP files and drawings to order from (`order6/`, `order7/`, `order8/`). Its [README](mech/housing/README.md) has the parts, the fasteners and the rebuild commands.
- `releases/<board>/v<version>/`: a release's order files and its frozen KiCad project, written by `pcbkit release` and never rewritten.
- `production/orders/<date>-<what>/`: an order's `order.toml` and the ORDER.md that `pcbkit production` writes from it.
- `sim/`: ngspice simulations of one LED channel (`channel.py`) and of the data link between two lights (`data_cable.py`), and the review's worst-case numbers (`worst_case.py`); tables and plots in `sim/results/`.
- `docs/previews/<board>/`: schematic PDF, board PNGs, 3D renders. `docs/previews/outline-presets.png` compares the board outline options.
- `docs/assembly/`, `docs/index.html`: the assembly guide and the front page. The guide's pictures come from `mech/housing/assembly_views.py`.
- **Board outline:** everything sits in a 50 mm core. The edge is a preset, `disc50` (current, and what the housing takes), `disc55`, `disc60` or `tabs3` (screw tabs). Change it with `scripts/set_outline.py`; see LAYOUT.md.
- `archive/v1-easyeda/`: the v1 EasyEDA exports, a KiCad import of the v1 board, its as-built netlist and the bodge guide.

Checks, previews and a release:

```bash
pcbkit erc boards/driver/driver.kicad_sch && python3 scripts/netcheck.py
pcbkit drc boards/driver/driver.kicad_pcb --save && pcbkit check boards/driver/driver.kicad_pcb
scripts/make_previews.sh all
pcbkit release --dry-run                                    # then pcbkit release: versioned order files in releases/ (PRODUCTION.md)
python3 sim/channel.py                                      # LED channel simulation
```

How the boards were generated. A released board is not regenerated: change it in place (LAYOUT.md, "Regenerating").

```bash
python3 scripts/sch_driver.py && python3 scripts/sch_led.py
scripts/make_led_pcb.sh && scripts/make_driver_pcb.sh --force --route
```

## BOM

- Driver: 22 lines, about $1.80 at qty 1 (bomi, 2026-11-17). JLC assembles 21 of them, 37 placements; J1 and J2 are soldered by hand. LED board: 3 lines, about $0.79 (bomi, 2026-11-14).
- The lenses, the fasteners and the other parts bought besides the boards are listed in [PRODUCTION.md](PRODUCTION.md), "Parts for the open orders".
- Each board has its own bomi project:

```bash
bomi --project boards/driver list --check
bomi --project boards/driver list --format markdown > docs/BOM_driver.md
bomi --project boards/led list --format markdown > docs/BOM_led.md
```

See [docs/BOM_driver.md](docs/BOM_driver.md), [docs/BOM_led.md](docs/BOM_led.md) and DESIGN.md §3. The v1 rationale doc is in `archive/v1-easyeda/rgb-spotlight-bom-v1.md`; its PT4115 connection tables are wrong.

## v1 (for reference)

![v1 PCB render](media/v1-render.png)
