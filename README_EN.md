# DDS Overdrive V1.0

[简体中文](README.md) · English · [Download the KernelSU module](https://github.com/bestoko/rg-dds-overdrive-ksu/releases/download/V1.0/rg-dds-overdrive-V1.0.zip)

System-wide LCD overdrive for the two 60 Hz screens on the **ANBERNIC RG DDS**. Tune each screen independently, preview changes live and restore a saved profile at boot. This build requires **V1.6.27, arm64 and a matching stock SurfaceFlinger binary**. Maintained by **Toko**.

## Tune while watching motion

The test starts on the top display with controls below. Swipe horizontally or watch the pattern move automatically. **Press Y or tap Swap** to preview on the bottom screen and adjust from the top. Each value stays with its physical screen.

<img src="docs/media/en.png" width="600" alt="DDS Shot capture showing the motion test above the English controls">

### Top display comparison

Left — stock response with OD off. Right — Max at 115%. [Download the frameless side-by-side MP4](https://github.com/bestoko/rg-dds-overdrive-ksu/releases/download/V1.0/stock-vs-max.mp4).

[![Top screen recordings with OD off and at 115%](docs/media/comparison.gif)](https://github.com/bestoko/rg-dds-overdrive-ksu/releases/download/V1.0/stock-vs-max.mp4)

Screen recording captures digital frames before the LCD responds. The two runs are aligned by pattern position to show the test at the same speed. To judge ghosting, switch presets on the handheld. Measuring physical response requires an external high-speed camera.

## Install

1. Check that KernelSU works and prepare a recovery path. Tested with KernelSU Next and Hybrid Mount 6.2.6.
2. In Modules, install the [Hybrid Mount metamodule](https://github.com/Hybrid-Mount/meta-hybrid_mount/releases). Reboot and verify that it is enabled. Resolve any conflicting mount provider first.
3. Download the module ZIP from [Releases](https://github.com/bestoko/rg-dds-overdrive-ksu/releases/tag/V1.0). Avoid the source archives. Install the local ZIP in Modules and reboot.
4. Expand **DDS Overdrive → Open**. The first launch installs the bundled dual-screen panel. Tap **EN**, enable OD and adjust the sliders. **Save profile** stores the switch, both strengths and language for the next session and boot. Exiting normally discards unsaved changes. Defaults are Chinese, OD off and 75% on both screens.

| Preset | When to use it |
|---|---|
| Off 0% | Compare with stock or bypass one display |
| Soft 50% | Reading, menus and everyday scrolling |
| Normal 75% | Start here for RPGs and emulators |
| Fast 100% | Action games and side-scrollers |
| Max 115% | Try if trails remain on Fast. Step down if bright or dark halos appear |

Use up/down to select and left/right to adjust. A confirms or cycles presets. L/R changes speed. START opens the guide. X asks for exit confirmation. Press B twice within two seconds on the main panel to quit.

## How it works

During SurfaceFlinger composition, the module compares each pixel with its previous target. It briefly drives a rising pixel brighter or a falling pixel darker, then returns to the intended color. The screens share a lookup table calibrated on the top panel, with independent strength controls. Pure black-to-white transitions leave little headroom. Panel voltage and refresh rate stay unchanged.

**Experimental system module.** Mounting replaces the compositor launcher and may cause a black screen. The module disables composition caching while loaded. Active overdrive forces GPU composition and may increase power use and frame times. Uninstall and reboot before firmware updates. For recovery, use KernelSU safe mode or run `touch /data/adb/modules/ddsod/disable` in a working root shell and reboot.

## Credits

Thanks to [ctyldsley/rg-dds-overdrive](https://github.com/ctyldsley/rg-dds-overdrive) for the original algorithm, calibration and compositor integration, and [Shigarui's fork](https://github.com/Shigarui/rg-dds-overdrive-Shig) for channel corrections. Framed screenshots and frame capture use [DDS Shot](https://github.com/bestoko/DDS-Shot). The upstream [MIT license](LICENSE) is retained.
