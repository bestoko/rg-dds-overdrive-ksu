#!/system/bin/sh
MODDIR=${0%/*}
EXPECTED=96f06b1d86e14d99b8c2854aac94ec83494bc970091b9b023a6fa960e0da0df2
for f in /system/bin/surfaceflinger "$MODDIR/system/bin/surfaceflinger_ddsod_real"; do
  if [ "$(sha256sum "$f" | cut -d ' ' -f1)" != "$EXPECTED" ] || [ "$(getprop ro.build.display.id)" != V1.6.27 ]; then
    touch "$MODDIR/disable"
    mv "$MODDIR/system" "$MODDIR/quarantined"
    /system/bin/log -t ddsod "unexpected compositor, reinstall required"
    exit 0
  fi
done
# If the previous boot never reached Android, do not mount the wrapper again.
if [ -f "$MODDIR/starting" ]; then
  touch "$MODDIR/disable"
  mv "$MODDIR/system" "$MODDIR/quarantined"
  exit 0
fi
touch "$MODDIR/starting"
resetprop -n debug.ddsod.mode 2
resetprop -n debug.sf.disable_client_composition_cache 1
resetprop -n debug.ddsod.armed 1
