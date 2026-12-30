# Scanner screen saver for KlipperScreen

**A red scanner, a big LED clock and your temperatures, instead of a black screen.** If you grew up with a certain talking black car, you'll know the look.

![The screen saver, moving](docs/scanner.gif)

- **Top:** the scanner, with its tail and glow
- **Middle:** the time, in 12 or 24 hours, the way KlipperScreen is set
- **Bottom:** nozzle and bed temperature, the nozzle size from your config, and a voice box that whispers to itself

One tap brings your normal screen back.

## Install

On the Pi that runs KlipperScreen:

```
cd ~
git clone https://github.com/cryptopivot/klipperscreen-scanner-saver.git
cd klipperscreen-scanner-saver
./install.sh
```

Then on the screen: **Settings, Screen Power Off Time**, and pick when it should come on. We use 30 minutes. Leave the one for printing on **Never** if you want to see your print.

## Take it off

```
cd ~/klipperscreen-scanner-saver
./install.sh remove
```

## How it works

KlipperScreen already has a screen saver: a black page with one big button on it. `saver.py` takes that one and draws on the button. `start.py` starts KlipperScreen with it. `install.sh` adds one small file to KlipperScreen's service, so none of KlipperScreen's own files change and its updates keep working. If our part ever breaks, KlipperScreen starts the plain way.

Want to see it right now?

```
pkill -USR1 -f "^$HOME/.KlipperScreen-env/bin/python .*/start.py"
```

Want to change it? Colors, lamps and layout are all in `knight.py`, and it's only drawing.

## What we tested

One printer, ours: a Voron 2.4 with a Raspberry Pi 5, Debian 13, KlipperScreen on Wayland (cage) and an 800 x 480 screen. There it takes about 17% of one of the four cores, and only while it shows.

**Not tested:** X11, screens standing upright, smaller Pis, more than one extruder. It should scale to other sizes, but we haven't seen it. If you try one of these, tell us how it went.

## Thanks

To [KlipperScreen](https://github.com/KlipperScreen/KlipperScreen) created by **Jordan Ruthe** and kept up by **Alfredo Monclus**, which this stands on.

Built by Field Pivot with help from our AI crew. License: AGPL-3.0, the same as KlipperScreen.
