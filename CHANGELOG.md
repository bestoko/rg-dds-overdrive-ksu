# Changelog

## v0.2.3

- A fresh install now switches overdrive on whatever the firmware version, with a note in the installer if it isn't the tested one. Before, it was left off on anything but V1.5.25.

## v0.2.2

- Overdrive now keeps its setting across a firmware change. v0.2.1 switched it off once, which meant it was certain not to run on new firmware that might be fine. A change of firmware is still noted in the log.

## v0.2.1

- If the firmware version changes (an update, then rooting again), overdrive is switched off once at the next boot and stays loaded. Turn it back on with the tile when you're happy the new firmware behaves.
- New: `test-pattern/motion.html`, a moving-object pattern for filming on/off comparisons.
- README: what to expect from firmware updates.

## v0.2.0

- Overdrive now uses a table measured on the panel (previous level x new level) instead of two fixed gains. The overshoot on small brightening steps has gone.
- `persist.ddsod.rise` and `persist.ddsod.fall` are now strengths as a percentage of the table. Defaults are 100 and 115. If you set these on v0.1, clear them or set them again.
- A replacement table can be loaded from `system/etc/ddsod_lut.bin` in the module without rebuilding.
- New: `test-pattern/cal.html`, `tools/calibrate.py` and `tools/make_lut.py` for calibrating your own unit.

## v0.1.0

- First release: system-wide overdrive inside SurfaceFlinger, Quick Settings tile, watchdog.
