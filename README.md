# RG DDS Overdrive

The Anbernic RG DDS has slow screens. Anything that moves leaves a trail of ghost copies behind it, on both panels, and there's no setting on the device that fixes it.

This is a system-wide fix - a Magisk module that adds LCD overdrive inside Android's own compositor. It works in every app and every emulator, there are no per-game shaders to set up, and it doesn't add a frame of input lag.

On my unit, grey-to-grey transitions went from 26-40 ms down to 6-16 ms. One refresh at 60 Hz is 16.7 ms, so those transitions now finish inside a single frame instead of smearing across two or three.

It needs root, and so far it's been tested on one device running firmware V1.5.25. Treat it as early work - the measurements are good, but I'd like more people to try it and report back.

## What it does to the screen

| Transition | Stock | With overdrive |
|---|---|---|
| Dark grey to mid grey (64 > 160) | 33 ms | 7 ms |
| Mid grey to light grey (128 > 192) | 26 ms | about 6 ms |
| Mid grey to dark grey (160 > 64) | 38 ms | 15 ms |
| Light grey to mid grey (192 > 128) | about 40 ms | 16 ms |
| Black to white | 17 ms | no change |
| White to black | 23 ms | no change |

Times are to 90% of the new level. I filmed a test pattern with a phone in slow motion, with half the screen corrected and the other half left alone in the same shot, then tracked the brightness of each band frame by frame. A phone camera isn't lab equipment, so read these as a fair before and after, not as certified figures.

Two limits worth knowing about:

- **Black to white and white to black don't improve.** Overdrive works by briefly pushing a pixel past its target, and you can't push past full black or full white.
- **Small brightening steps overshoot slightly** on the default settings (about 11% on the mid grey to light grey step). The gains are adjustable - see [Tuning](#tuning).

Both screens get the same correction with the same settings. I tuned it on the top screen and haven't filmed the bottom one yet, so the bottom panel's numbers are an assumption for now.

## What it costs

Rough estimates, measured on one device. Good enough to tell you whether to worry, which I don't think you need to.

| | Overdrive off | Overdrive on |
|---|---|---|
| GPU busy, static screen | 0% | 0% |
| GPU busy, full-screen 60 fps motion | about 3% | 8-9% |
| Power draw during that motion | baseline | about 0.1 W more |
| Added frames of input lag | - | none |

- **GPU.** The correction is two full-screen passes per frame at 720x1200, plus the compositor drawing on the GPU instead of using hardware overlays. On a pattern that changes the whole screen every frame, that took the GPU from about 3% busy to 8-9%. When nothing on screen is changing no frames are drawn at all, so a static screen costs nothing.
- **Battery.** Five back-to-back comparisons put the extra draw between nothing and 0.3 W, mostly around 0.1 W. The whole device was pulling 2-3 W during that test, and about 9 W with the CPU pinned. So I'd estimate somewhere between 1% and 5% of battery life depending on what you're running - roughly 15 to 30 minutes off a full charge of light use, and a couple of minutes off a heavy session. That assumes the 6,116 mAh the battery reports and a typical cell voltage, so it's a ballpark.
- **Input lag.** None added, by design. The frame is corrected in place before it leaves the compositor and goes out in the same refresh it always would have. Over a 10 second run of the test pattern, 604 frames were drawn with none missed and none late, and the compositor averaged 2.2 ms of work per frame. I haven't measured end-to-end latency with a proper tester.

What I haven't tested yet is a heavy emulator (PS2, Switch) that's already using most of the GPU. The cost should stay small at this resolution, but that's a prediction. The tile below makes it easy to compare for yourself.

## Before you start

- An Anbernic RG DDS on firmware **V1.5.25**. On any other firmware the module still installs, but it leaves overdrive switched off until you turn it on yourself.
- **Root with Magisk.** The bootloader on my unit came unlocked from the factory, which makes this fairly painless - see [docs/rooting.md](docs/rooting.md).
- A computer with `adb` is handy but not essential once you're rooted.

This replaces the launcher for Android's compositor (SurfaceFlinger), which is about as central as system software gets. It has a watchdog that backs itself out if the compositor won't start, and I've tested that it works, but you're modifying your device at your own risk.

## Install

1. Root the device with Magisk if you haven't already ([guide](docs/rooting.md)).
2. Download `rg-dds-overdrive-v0.1.0.zip` and `ddsod-tile.apk` from [Releases](https://github.com/ctyldsley/rg-dds-overdrive/releases/latest).
3. In the Magisk app go to Modules > Install from storage, pick the zip, then reboot.
4. Install `ddsod-tile.apk`, edit your Quick Settings and add the **Overdrive** tile.
5. Tap the tile. Magisk should ask whether to give it root the first time - allow it.

Or from a computer:

```
adb push rg-dds-overdrive-v0.1.0.zip /data/local/tmp/
adb shell su -c "magisk --install-module /data/local/tmp/rg-dds-overdrive-v0.1.0.zip"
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
| `persist.ddsod.mode` | `0` hook not loaded (applies at next boot), `1` loaded but off, `2` logging only, `3` overdrive on | `3` on V1.5.25, otherwise `1` |
| `persist.ddsod.rise` | Gain for pixels getting brighter, x100 | `50` |
| `persist.ddsod.fall` | Gain for pixels getting darker, x100 | `70` |
| `persist.ddsod.split` | `1` corrects only half of each screen, for side-by-side comparisons | `0` |
| `persist.ddsod.stats` | `1` logs frame statistics once a second (`logcat -s ddsod`) | `0` |

## Tuning

The correction is `output = current + gain x (current - previous)` for every pixel, with one gain for brightening and one for darkening. The panel is slower going dark, which is why the fall gain is higher.

If you see bright fringes on moving edges, lower `persist.ddsod.rise`. If you still see dark trails, raise `persist.ddsod.fall`. Changes are picked up within about a second while the screen is moving.

There's a test pattern in [test-pattern/](test-pattern/) that flips bands between grey levels and scrolls a block across the screen. Turn on `persist.ddsod.split` and you get corrected and uncorrected halves next to each other, which is how I filmed the comparison above.

Two fixed gains are a simplification. A proper overdrive table has a different value for every start and end level, and that's the obvious next step - it should deal with the overshoot on small steps.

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
- The bottom screen on camera.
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
| `test-pattern/` | Test patterns for filming and tuning |
| `tools/` | Scripts for reading and patching the device tree, and for measuring response from video |
| `docs/` | Rooting guide, how it works, and everything I measured |

## Contributing

Measurements from other units are the most useful thing right now, followed by a proper per-level overdrive table.

I'd also like to see this end up somewhere better than a Magisk module. Built into a custom ROM's compositor it wouldn't need the preload trick at all, so if you work on GammaOS or anything similar for this device, [docs/findings.md](docs/findings.md) has what you'd need to know and I'm happy to help.

## Licence

MIT - see [LICENSE](LICENSE). Not affiliated with Anbernic.
