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

(
  until [ "$(getprop sys.boot_completed)" = 1 ]; do sleep 2; done
  sleep 5
  [ -f "$MODDIR/disable" ] && exit
  rm -f "$MODDIR/starting"
  sh "$MODDIR/control.sh" restore
) &
sleep 8
last=$(pidof surfaceflinger || pidof surfaceflinger_ddsod_real); crashes=0; missing=0
i=0
while [ $i -lt 30 ]; do
  sleep 4; i=$((i+1))
  p=$(pidof surfaceflinger || pidof surfaceflinger_ddsod_real)
  if [ -z "$p" ]; then missing=$((missing+1)); else
    if [ -n "$last" ] && [ "$p" != "$last" ]; then
      crashes=$((crashes+1))
      log "watchdog: SF restarted (pid $last -> $p), crash #$crashes"
    fi
    last=$p; missing=0
  fi
  if [ $crashes -ge 3 ] && [ "$(getprop debug.ddsod.mode)" != "0" ]; then
    log "watchdog: compositor crashed $crashes times, disabling hook and module"
    resetprop -n debug.ddsod.mode 0
    rm -f "$MODDIR/armed"
    touch "$MODDIR/disable"
    exit 1
  fi
  if [ $missing -ge 10 ]; then
    log "watchdog: compositor not running for $missing checks, disabling module"
    touch "$MODDIR/disable"; exit 1
  fi
done
log "watchdog: monitoring complete, SF stable (pid $last)"
