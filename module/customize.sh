[ "$KSU" = true ] || abort "! KernelSU required"
[ "$(getprop ro.build.display.id)" = V1.6.27 ] || abort "! Requires V1.6.27"
M=/data/adb/modules/hybrid_mount
[ -f "$M/module.prop" ] && [ ! -f "$M/disable" ] && [ ! -f "$M/remove" ] || abort "! Enable Hybrid Mount first"
[ "$(getprop ro.product.model)" = "RG DDS" ] || abort "! This module is only for the Anbernic RG DDS"
[ "$ARCH" = "arm64" ] || abort "! Unsupported architecture: $ARCH"

# The module replaces /system/bin/surfaceflinger with a small launcher, so it needs its
# own copy of this firmware's compositor to start. Nothing from Anbernic ships in the zip.
SF=/system/bin/surfaceflinger
[ -f /system/bin/surfaceflinger_ddsod_real ] && SF=/system/bin/surfaceflinger_ddsod_real
REAL=$MODPATH/system/bin/surfaceflinger_ddsod_real
SIZE=$(stat -c %s "$SF" 2>/dev/null)
[ -n "$SIZE" ] && [ "$SIZE" -gt 1000000 ] || abort "! Could not find the stock compositor at $SF"
ui_print "- Copying this firmware's compositor ($SIZE bytes)"
cp -f "$SF" "$REAL" || abort "! Copy failed"
cmp -s "$SF" "$REAL" || abort "! Copy does not match the original"

set_perm_recursive "$MODPATH" 0 0 0755 0644
set_perm "$MODPATH/system/bin/surfaceflinger" 0 2000 0755 u:object_r:surfaceflinger_exec:s0
set_perm "$REAL" 0 2000 0755 u:object_r:system_file:s0
set_perm "$MODPATH/system/lib64/libddsod.so" 0 0 0644 u:object_r:system_lib_file:s0
set_perm "$MODPATH/post-fs-data.sh" 0 0 0755
set_perm "$MODPATH/service.sh" 0 0 0755
set_perm "$MODPATH/uninstall.sh" 0 0 0755

[ "$(sha256sum "$REAL" | cut -d ' ' -f1)" = 96f06b1d86e14d99b8c2854aac94ec83494bc970091b9b023a6fa960e0da0df2 ] || abort "! Unexpected SurfaceFlinger build"
ui_print "- Open WebUI after reboot. Both panels default to 75%, master off."
