# RG DDS Overdrive

The Anbernic RG DDS has slow screens. Anything that moves leaves a trail of ghost copies behind it, on both panels, and there's no setting on the device that fixes it.

This is a system-wide fix - a Magisk module that adds LCD overdrive inside Android's own compositor. It works in every app and every emulator, there are no per-game shaders to set up, and it doesn't add a frame of input lag.

On my unit, grey-to-grey transitions went from 24-40 ms down to 8-13 ms. One refresh at 60 Hz is 16.7 ms, so those transitions now finish inside a single frame instead of smearing across two or three.

It needs root, and so far it's been tested on one device running firmware V1.5.25. Treat it as early work - the measurements are good, but I'd like more people to try it and report back.

## What it does to the screen

| Transition | Stock | With overdrive |
|---|---|---|
| Dark grey to mid grey (64 > 160) | 24 ms | 8 ms |
| Mid grey to light grey (128 > 192) | 30 ms | 12 ms |
| Mid grey to dark grey (160 > 64) | 35 ms | 13 ms |
| Light grey to mid grey (192 > 128) | 40 ms | 13 ms |
| Black to white | 13 ms | no change |
| White to black | 26 ms | no change |

Times are to 90% of the new level. I filmed a test pattern with a phone in slow motion, with half the screen corrected and the other half left alone in the same shot, then tracked the brightness of each band frame by frame. A phone camera isn't lab equipment and the figures move by a few milliseconds from clip to clip, so read these as a fair before and after, not as certified figures. Both columns come from the same split-screen clips, which is why the black and white rows differ a little from the stock measurements in [docs/findings.md](docs/findings.md).

The correction comes from a table measured on the panel itself - for every pair of start and end levels, the value that lands the pixel on target after exactly one frame. The dark grey to mid grey step overshot by about 3% on film. Nothing else overshot or undershot by more than the uncorrected half of the screen did.

One limit worth knowing about: **black to white and white to black don't improve.** Overdrive works by briefly pushing a pixel past its target, and you can't push past full black or full white. Anything starting from or heading to the extremes gets less help than the mid greys do.

Both screens get the same table. I measured it on the top screen and haven't filmed the bottom one yet, so the bottom panel's numbers are an assumption for now.

## What it costs

Rough estimates, measured on one device. The GPU and frame figures are from v0.2. The power figures are from v0.1 and I haven't repeated them - the GPU load came out the same, so I'd expect the power to as well. Good enough to tell you whether to worry, which I don't think you need to.

| | Overdrive off | Overdrive on |
|---|---|---|
| GPU busy, static screen | 0% | 0% |
| GPU busy, full-screen 60 fps motion | about 3% | 8-9% |
| Power draw during that motion | baseline | about 0.1 W more |
| Added frames of input lag | - | none |

- **GPU.** The correction is two full-screen passes per frame at 720x1200, plus the compositor drawing on the GPU instead of using hardware overlays. On a pattern that changes the whole screen every frame, that took the GPU from about 3% busy to 8-9%. When nothing on screen is changing no frames are drawn at all, so a static screen costs nothing.
- **Battery.** Five back-to-back comparisons put the extra draw between nothing and 0.3 W, mostly around 0.1 W. The whole device was pulling 2-3 W during that test, and about 9 W with the CPU pinned. So I'd estimate somewhere between 1% and 5% of battery life depending on what you're running - roughly 15 to 30 minutes off a full charge of light use, and a couple of minutes off a heavy session. That assumes the 6,116 mAh the battery reports and a typical cell voltage, so it's a ballpark.
- **Input lag.** None added, by design. The frame is corrected in place before it leaves the compositor and goes out in the same refresh it always would have. Over a 10 second run of the test pattern, 602 frames were drawn with none missed and none late, and the compositor averaged 1.2 ms of work per frame. I haven't measured end-to-end latency with a proper tester.

What I haven't tested yet is a heavy emulator (PS2, Switch) that's already using most of the GPU. The cost should stay small at this resolution, but that's a prediction. The tile below makes it easy to compare for yourself.

## Before you start

- An Anbernic RG DDS on firmware **V1.5.25**. That's the only version I've tested. The module installs and switches on the same way on any other firmware, and the installer tells you if yours isn't the tested one.
- **Root with Magisk.** The bootloader on my unit came unlocked from the factory, which makes this fairly painless - see [docs/rooting.md](docs/rooting.md).
- A computer with `adb` is handy but not essential once you're rooted.

This replaces the launcher for Android's compositor (SurfaceFlinger), which is about as central as system software gets. It has a watchdog that backs itself out if the compositor won't start, and I've tested that it works, but you're modifying your device at your own risk.

## Install

1. Root the device with Magisk if you haven't already ([guide](docs/rooting.md)).
2. Download `rg-dds-overdrive-v0.2.3.zip` and `ddsod-tile.apk` from [Releases](https://github.com/ctyldsley/rg-dds-overdrive/releases/latest).
3. In the Magisk app go to Modules > Install from storage, pick the zip, then reboot.
4. Install `ddsod-tile.apk`, edit your Quick Settings and add the **Overdrive** tile.
5. Tap the tile. Magisk should ask whether to give it root the first time - allow it.

Or from a computer:

```
adb push rg-dds-overdrive-v0.2.3.zip /data/local/tmp/
adb shell su -c "magisk --install-module /data/local/tmp/rg-dds-overdrive-v0.2.3.zip"
adb reboot
adb install ddsod-tile.apk
adb shell cmd statusbar add-tile io.github.ctyldsley.ddsod/.OdTile
```

Nothing of Anbernic's is in the download. The installer copies your own firmware's compositor into the module on the device, and refreshes that copy at boot if the firmware changes.

## Using it

The **Overdrive** tile switches it on and off. It takes effect within half a second and doesn't need a reboot. Off means the display goes back to its normal path, so there's no GPU or battery cost while it's off.

Everything is controlled by system properties, if you'd rather use a terminal (`su -c setprop <name> <value>`):

| Property | What it does | Default |
|---|---|---|
| `persist.ddsod.mode` | `0` hook not loaded (applies at next boot), `1` loaded but off, `2` logging only, `3` overdrive on | `3` |
| `persist.ddsod.rise` | Strength of the correction for pixels getting brighter, as a percentage of the measured table | `100` |
| `persist.ddsod.fall` | The same for pixels getting darker | `115` |
| `persist.ddsod.split` | `1` corrects only half of each screen, for side-by-side comparisons | `0` |
| `persist.ddsod.stats` | `1` logs frame statistics once a second (`logcat -s ddsod`) | `0` |

## Tuning

You shouldn't need to. The defaults are what I measured and then checked on film. If your panel behaves differently, there are two strength settings that scale how far the table pushes: `100` is the table as measured, `0` is no correction.

If you see bright fringes on moving edges, lower `persist.ddsod.rise`. If you still see dark trails, raise `persist.ddsod.fall`. Changes are picked up within about a second while the screen is moving.

The fall setting defaults to 115 because the table as measured turned out slightly gentle on falls to dark greys. At 100 the mid grey to dark grey step took 27 ms, and at 115 it takes 13 ms with no undershoot.

There's a test pattern in [test-pattern/](test-pattern/) that flips bands between grey levels and scrolls a block across the screen. Turn on `persist.ddsod.split` and you get corrected and uncorrected halves next to each other, which is how I filmed the comparison above.

### Calibrating your own unit

Panels vary, so the table from my unit may not be the best one for yours. Measuring your own takes one slow-motion clip:

1. Switch overdrive off and open [`test-pattern/cal.html`](test-pattern/cal.html) full screen. It's a 9x9 grid where every cell flashes from one grey level to another for a single frame.
2. Film it in your phone's fastest slow-motion mode, grid filling the frame, phone held still.
3. Run [`tools/calibrate.py`](tools/calibrate.py) on the clip to get a table, then [`tools/make_lut.py`](tools/make_lut.py) to turn it into `src/lut.h` or a binary file.

The binary file can go straight into the installed module as `/data/adb/modules/ddsod/system/etc/ddsod_lut.bin` and is picked up at the next reboot, so you can try a table without rebuilding anything (reinstalling the module removes it). The steps are written up in [docs/findings.md](docs/findings.md#calibrating-the-table).

If you do calibrate a unit, please share the table. Two or three from different devices would show how much panels really vary.

## Firmware updates

**A firmware update removes root, and overdrive stops until you root again.** That part is safe - without Magisk nothing loads the module, and the device boots as stock.

**Only V1.5.25 has been tested.** I haven't seen an Anbernic update for this device yet, so I don't know whether one will install over a rooted device, or whether the hook will still work afterwards. What happens once you've rooted again:

- The module copies the new firmware's compositor by itself at boot, so it isn't left running an old one.
- Overdrive keeps whatever setting it had. If it was on, it's on. You don't need to reinstall the module or download a new version - it stays on the device through the update and comes back when root does.
- If the compositor won't start with the hook, the watchdog backs it out (see below).

A small update on the same Android version will probably be fine. A jump to a new Android version could break the hook in ways the watchdog can't see, such as a picture that boots but looks wrong. If that happens, switch it off with the tile and please open an issue. If the screen is too broken to reach the tile, `adb shell su -c "setprop persist.ddsod.mode 0"` and a reboot stops the hook loading, and flashing the stock `init_boot` removes root and the module with it.

**Root again with the new firmware's own `init_boot`.** Never flash the patched image from the old firmware onto the new one. The steps are in [docs/rooting.md](docs/rooting.md).

## If something goes wrong

- **Turn it off:** tap the tile, or `su -c setprop persist.ddsod.mode 1`.
- **Stop the hook loading at all:** `su -c setprop persist.ddsod.mode 0` and reboot.
- **Compositor won't start:** the module's watchdog handles this by itself. If the compositor crashes three times it switches the hook off, and if the compositor isn't running at all it disables the whole module and reboots. I tested the second case by deliberately breaking the install - the device was back up on the stock compositor in about 90 seconds.
- **Remove it:** delete the module in the Magisk app and reboot. From a computer, `adb shell su -c "touch /data/adb/modules/ddsod/remove"` and reboot does the same.
- **Unroot:** flash the stock `init_boot` back ([rooting guide](docs/rooting.md#going-back-to-stock)).

## How it works

Short version: SurfaceFlinger draws each finished frame with OpenGL. The module preloads a small library into it that watches for the moment a display's frame is complete, compares it with the previous frame, and rewrites it in place with each changing pixel pushed a little past its target. The panel's slow response then lands on the right value sooner.

If a corrected frame is the last one before the screen goes still, the library asks for one more frame so the overshoot never stays on screen.

The longer version, including the parts that were awkward, is in [docs/how-it-works.md](docs/how-it-works.md).

## What didn't work

Before any of this I tried the hardware route - raising the panel's drive voltage through the device tree. I tested two higher settings and measured both. Neither made any difference to response time, so that's a dead end, and the device is back on its stock values. The details and the script are in [docs/findings.md](docs/findings.md) so nobody has to repeat it.

Both panels are fixed at 60 Hz, and the panel controller has no overdrive feature of its own to switch on.

## Not tested yet

- Heavy emulators (PS2, Switch) sharing the GPU with the correction.
- The bottom screen on camera, and whether it wants its own table.
- Colours. The table was measured with greys and is applied to red, green and blue separately.
- Battery life measured over a full discharge, not estimated.
- DRM-protected video. The module forces the compositor to draw everything on the GPU, and protected video may not like that. If a streaming app shows a black picture, switch the tile off.
- Other firmware versions and custom ROMs such as GammaOS.
- More than one device.

If you try any of these, please open an issue with what you found - working or not.

## Building it yourself

You need the Android NDK (I used r27c) and Python 3 for the module, plus a JDK and the Android SDK build tools for the tile.

```
NDK=/path/to/android-ndk-r27c ./build.sh
ANDROID_HOME=/path/to/Android/Sdk ./tile/build.sh
```

Both write to `out/`. They run in Git Bash on Windows and should run as they are on Linux and macOS, though Windows is the only one I've built on.

| Path | What's in it |
|---|---|
| `src/` | The hook library (`ddsod.c`, `repaint.c`) and the launcher that loads it (`wrapper.c`) |
| `module/` | Magisk module scripts: installer, boot script, watchdog |
| `tile/` | The Quick Settings tile app |
| `test-pattern/` | Test patterns for filming, tuning and calibrating |
| `tools/` | Scripts for calibrating the overdrive table, measuring response from video, and reading and patching the device tree |
| `docs/` | Rooting guide, how it works, and everything I measured |

## Contributing

Measurements and tables from other units are the most useful thing right now.

I'd also like to see this end up somewhere better than a Magisk module. Built into a custom ROM's compositor it wouldn't need the preload trick at all, so if you work on GammaOS or anything similar for this device, [docs/findings.md](docs/findings.md) has what you'd need to know and I'm happy to help.

## Licence

MIT - see [LICENSE](LICENSE). Not affiliated with Anbernic.
