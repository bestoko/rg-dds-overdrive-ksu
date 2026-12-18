# Rooting the RG DDS

The overdrive module needs real root, which on this device means Magisk. This is what worked on my unit (firmware V1.5.25, Android 16). It's a fairly standard Magisk install, with a couple of things specific to the DDS.

Rooting is your own risk. It can upset banking apps and anything else that checks for a modified device, and a firmware update will remove it.

## What doesn't count as root

Worth knowing before you spend time on it - the DDS ships with two things that look like root and aren't enough:

- `/system/bin/anbernicsu root <command>` gives you user ID 0, but it stays inside the shell's SELinux sandbox. It can't read partitions or touch display settings.
- The root scripts screen in the RG Settings app has the same problem. It runs as ID 0 in a confined domain, one line at a time.

Neither can load a module into the compositor.

## What you need

- A computer with `adb` and `fastboot` ([Android platform tools](https://developer.android.com/tools/releases/platform-tools)), and USB debugging switched on in the DDS's developer options.
- The Magisk APK from the [official releases page](https://github.com/topjohnwu/Magisk/releases). I used v31.1. Don't download Magisk from anywhere else.
- The stock `init_boot` image for **your exact firmware**. See below.

## 1. Check your firmware and slot

```
adb shell getprop ro.build.display.id
adb shell getprop ro.boot.slot_suffix
```

Mine reports `V1.5.25` and `_b`. The slot tells you which partition to flash later - `init_boot_b` for `_b`, `init_boot_a` for `_a`.

## 2. Get the stock init_boot image

Anbernic's images aren't in this repo and won't be. The [DenrianWeiss/dds-linux](https://github.com/DenrianWeiss/dds-linux) project has a pack of stock images in its `blob/` folder, taken from another unit.

The `init_boot_b` image in that pack carried exactly the same build stamp as my device, which is why I trusted it. The slot A images in the same pack are from an older build, so don't assume the two slots match.

If your firmware isn't V1.5.25, find the image for the version you're on. Flashing an `init_boot` from a different build is the easiest way to end up with a device that won't start. That's recoverable by flashing the right one, but it's a bad afternoon.

Keep the untouched stock image somewhere safe. It's your way back.

## 3. Patch it with Magisk

1. Install the Magisk APK on the DDS: `adb install Magisk-v31.1.apk`
2. Copy the stock image over: `adb push init_boot_b.img /sdcard/Download/`
3. Open Magisk, tap Install, choose **Select and Patch a File**, and pick the image.
4. Copy the result back: `adb pull /sdcard/Download/magisk_patched-XXXXX.img` (Magisk shows you the real file name when it finishes).

A note on what I did differently: I patched the image from the command line with Magisk's own `boot_patch.sh` instead of through the app, with verity and encryption left as they were. That gives the same image, but it meant Magisk reported its environment as incomplete on first boot and I had to copy its support files into `/data/adb/magisk` by hand. Patching through the app is the normal route and should set that up for you - I haven't run it that way on this device, so tell me if it doesn't.

## 4. Flash it

The bootloader on my unit was already unlocked out of the box, so there was no unlock step and no data wipe.

```
adb reboot fastboot
fastboot flash init_boot_b magisk_patched-XXXXX.img
fastboot reboot
```

Use `init_boot_a` if your slot is `_a`. If fastboot refuses with a message about the device being locked, your unit isn't unlocked like mine and you'll need to deal with that first - unlocking normally wipes the device.

## 5. Check it worked

Open the Magisk app. If it says it needs additional setup, let it do that and reboot. Then:

```
adb shell su -c id
```

Approve the prompt on the device. You're rooted if it prints `uid=0(root)`. If you get "Permission denied" with no prompt, which is what happened to me, open the Magisk app and allow Shell under Superuser, then try again.

## Going back to stock

Flash the untouched image from step 2:

```
adb reboot fastboot
fastboot flash init_boot_b init_boot_b.img
fastboot reboot
```

Remove the overdrive module in Magisk first if you have it installed. With Magisk gone its modules stop loading anyway, but it's tidier.
