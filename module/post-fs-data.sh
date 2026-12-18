#!/system/bin/sh
# Runs before SurfaceFlinger starts.
MODDIR=${0%/*}
REAL=$MODDIR/system/bin/surfaceflinger_ddsod_real
STOCK=/system/bin/surfaceflinger

# If this script can still see the firmware's own compositor (a file far bigger than the
# launcher this module puts in its place), keep the module's copy in step with it. A
# firmware update then cannot leave a stale compositor behind, and a damaged copy heals.
SIZE=$(stat -c %s "$STOCK" 2>/dev/null)
if [ -n "$SIZE" ] && [ "$SIZE" -gt 1000000 ] && ! cmp -s "$STOCK" "$REAL"; then
  cp -f "$STOCK" "$REAL.new" && chown 0:2000 "$REAL.new" && chmod 0755 "$REAL.new" \
    && chcon u:object_r:system_file:s0 "$REAL.new" && mv -f "$REAL.new" "$REAL" \
    && /system/bin/log -t ddsod "refreshed compositor copy from firmware"
fi

# If the firmware has changed since overdrive was last running (an update, then rooting
# again), leave the hook loaded but switch overdrive off, once. Nobody has tested the new
# firmware, so the owner turns it back on with the tile and it then stays on.
FW=$(getprop ro.build.display.id)
STAMP=$MODDIR/firmware
if [ -n "$FW" ] && [ "$(cat "$STAMP" 2>/dev/null)" != "$FW" ]; then
  if [ -f "$STAMP" ] && [ "$(resetprop -p persist.ddsod.mode)" = "3" ]; then
    resetprop -p persist.ddsod.mode 1
    /system/bin/log -t ddsod "firmware changed to $FW, overdrive switched off until turned on again"
  fi
  echo "$FW" > "$STAMP"
fi

# Let the launcher (running as surfaceflinger) start that copy.
magiskpolicy --live "allow surfaceflinger system_file file { read open getattr map execute execute_no_trans }"
# Re-render every frame so a corrected frame is never re-presented from cache.
resetprop debug.sf.disable_client_composition_cache 1
