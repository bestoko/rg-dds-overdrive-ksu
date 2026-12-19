#!/system/bin/sh
# Watchdog: if the compositor will not stay up with the hook, switch the hook off.
MODDIR=${0%/*}
log() { /system/bin/log -t ddsod "$1"; }

BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)
OD_VER=$(grep '^version=' "$MODDIR/module.prop" 2>/dev/null | cut -d= -f2)
TURNIP_DIR="/data/adb/modules/shigarui-turnip"
TURNIP_VER=""
[ -f "$TURNIP_DIR/module.prop" ] && TURNIP_VER=$(grep '^version=' "$TURNIP_DIR/module.prop" 2>/dev/null | cut -d= -f2)
log "watchdog: boot_id=$BOOT_ID overdrive=$OD_VER turnip=$TURNIP_VER"

sleep 8
last=$(pidof surfaceflinger); crashes=0; missing=0
i=0
while [ $i -lt 30 ]; do
  sleep 4; i=$((i+1))
  p=$(pidof surfaceflinger)
  if [ -z "$p" ]; then missing=$((missing+1)); else
    if [ -n "$last" ] && [ "$p" != "$last" ]; then
      crashes=$((crashes+1))
      log "watchdog: SF restarted (pid $last -> $p), crash #$crashes"
    fi
    last=$p; missing=0
  fi
  if [ $crashes -ge 3 ] && [ "$(getprop persist.ddsod.mode)" != "0" ]; then
    log "watchdog: compositor crashed $crashes times, disabling hook (not module)"
    setprop persist.ddsod.mode 0
    crashes=0
  fi
  if [ $missing -ge 10 ]; then
    log "watchdog: compositor not running for $missing checks, disabling module and rebooting"
    touch "$MODDIR/disable"; reboot
  fi
done
log "watchdog: monitoring complete, SF stable (pid $last)"
