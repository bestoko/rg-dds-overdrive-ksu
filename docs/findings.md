# Findings

Everything I measured or ruled out along the way, so nobody has to repeat it. All of it comes from one RG DDS on firmware V1.5.25.

## The hardware

| | Top screen | Bottom screen |
|---|---|---|
| Resolution | 720x1200 | 720x960 |
| Controller | NV3051F | NV3051F |
| Interface | DSI video mode, 2 lanes | DSI video mode, 2 lanes |
| Refresh | 60 Hz, fixed | 60 Hz, fixed |
| Connector | DSI-1 | DSI-2 |

- Android 16, Qualcomm SoC (board name `pineapple`), Adreno GPU, kernel 6.1.
- SurfaceFlinger renders with Skia's GL backend.
- The bootloader was unlocked from the factory and the device uses A/B slots.
- The two panels have near-identical initialisation sequences.
- The battery reports a design capacity of 6,116 mAh.

## Stock response times

Measured on the top screen from slow-motion phone footage of [the test pattern](../test-pattern/index.html), to 90% of the new level:

| Transition | Time |
|---|---|
| Black to white | 17 ms |
| White to black | 23 ms |
| Grey to grey | 30-41 ms |

Grey transitions took 40-50 ms to reach 95%. At 60 Hz a frame lasts 16.7 ms, so a grey pixel is still on its way two refreshes later. That matches what you see by eye, which is three or four fading copies behind anything that moves.

## Dead end: drive voltage

The NV3051F sets its positive and negative drive voltages with two registers in the panel's start-up sequence, which lives in the device tree overlay (`dtbo`):

| Register | Meaning | Stock value | Voltage |
|---|---|---|---|
| `37h` | VGMP | `9C` | 4.605 V |
| `38h` | VGMN | `A7` | -4.588 V |

The chip allows up to about 5.85 V. A higher drive voltage usually means faster liquid crystal, so this looked like a free win that needed no root at all, only a `fastboot flash dtbo_b`.

I tested two settings on the top panel:

| Test | `37h` | `38h` | Roughly | Result |
|---|---|---|---|---|
| 1 | `BC` | `C7` | +/-5.0 V | No measurable change |
| 2 | `EC` | `F7` | +/-5.6 V | Same as stock, within noise |

Neither changed the response time. Early on I thought the second one had helped, but that turned out to be a mistake in my own measurement, and a proper stock baseline showed the same numbers. The device is back on its stock `dtbo`.

[`tools/patch_dtbo.py`](../tools/patch_dtbo.py) is the script that made those images, and [`tools/fdt.py`](../tools/fdt.py) prints what's in a `dtbo`. They're here for anyone who wants to look at the panel setup. I wouldn't spend more time on voltage.

## Not tried: refresh rate

Both panels run at a fixed 60 Hz. The bottom panel's timings have a lot of spare vertical blanking (around 180 lines), which might leave room to raise its refresh rate by editing the timings in the device tree. I haven't tried it. A higher refresh rate wouldn't fix slow pixels anyway, it would just show the ghosting in finer steps.

## Proof that overdrive works on this panel

Before rooting anything I checked the idea with a web page. [`test-pattern/od.html`](../test-pattern/od.html) flips three bands between grey 64 and grey 160. The first band is plain. The other two show a more extreme value for the single frame after each flip, which is overdrive done by hand in JavaScript.

| Going brighter (64 > 160) | Time to 90% |
|---|---|
| Plain | about 47 ms, and still not fully settled after 83 ms |
| One frame at 208 first | about 12 ms, no real overshoot |
| One frame at 255 first | Too much - overshoots and is slow to recover |

| Going darker (160 > 64) | Time to 90% |
|---|---|
| Plain | about 44 ms |
| One frame at 24 first | about 34 ms |
| One frame at 0 first | Settles inside the first frame |

So the panel responds well to overdrive, and it wants different treatment in each direction - moderate when brightening, aggressive when darkening. That's why the module has separate rise and fall gains.

## Results with the module

Gains at their defaults (rise 50, fall 70), half the screen corrected and half not, filmed in one shot:

| Transition | Uncorrected | Corrected |
|---|---|---|
| 64 > 160 | 33 ms | 7 ms |
| 128 > 192 | 26 ms | about 6 ms, with about 11% overshoot |
| 160 > 64 | 38 ms | 15 ms |
| 192 > 128 | about 40 ms | 16 ms |
| Black <> white | unchanged | unchanged |

The darkening transitions showed no undershoot.

## Performance and power

**Frame timing.** Android's own frame statistics over 10 seconds of the test pattern with overdrive on: 604 frames, 0 missed, 0 janky, 2.2 ms average render time in the compositor.

**GPU.** Read from the Adreno driver's busy counter while Chrome showed the pattern full screen at 60 fps:

| | GPU busy |
|---|---|
| Overdrive off | 3.0-3.3% |
| Overdrive on | 8.2-9.1% |
| Static home screen, either way | 0% |

The GPU reported a clock of 736 MHz throughout, out of a maximum of 950 MHz.

**Power.** I couldn't unplug the device while testing, so I measured whole-device power as USB input power minus the power going into the battery, switching overdrive on and off every 15 to 25 seconds on the same content. The differences between each off and on pair were:

| Pair | Extra power with overdrive on |
|---|---|
| 1 | 295 mW |
| 2 | 83 mW |
| 3 | 129 mW |
| 4 | 71 mW |
| 5 | -7 mW |

Readings wandered between about 1.8 W and 2.9 W over the run, more than the difference being measured, so this is a noisy number. About 0.1 W is my best estimate. For scale, the device drew about 9 W with six CPU threads pinned.

A full battery rundown with it on and off would settle it properly. I haven't done one.

## How I measured response time

1. Serve [`test-pattern/`](../test-pattern/) from a computer, forward the port with `adb reverse`, and open it in Chrome on the DDS. Tap the page to go full screen.
2. Film it with a phone in its fastest slow-motion mode, held still, with the bands filling the frame.
3. Use `ffmpeg` to crop a thin strip that runs across all the bands, scale it down, and write it out as raw greyscale frames.
4. Run [`tools/curve.py`](../tools/curve.py) over that. It averages each band in every frame and writes the brightness curves out as JSON. The band positions are set at the top of the script and need adjusting to your crop.

The steady white band in the pattern is a reference. If its brightness wanders, the camera's exposure is drifting and the clip isn't usable.

The script undoes the camera's gamma with a plain 2.2 curve, which is an approximation. That's fine for comparing two halves of the same shot and not good enough for absolute figures.

## For ROM developers

If you maintain a ROM for this device and want to build overdrive in properly:

- The correction needs the final composed frame for each display and the previous one. The end of the renderer's draw for a display's output buffer is the place.
- Everything has to be composed on the GPU while it's active. Layers sent to hardware overlays bypass it.
- After any corrected frame, schedule one more, or the overshoot stays on screen when motion stops.
- Don't feed corrected frames back in as "previous".
- Rise and fall need different strengths on this panel. A per-level table would beat the two gains used here.
- The cost at these resolutions is small - see the numbers above.

[how-it-works.md](how-it-works.md) covers how the module does each of these from outside the compositor.
