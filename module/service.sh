#!/system/bin/sh
# Watchdog: if the compositor will not stay up with the hook, switch the hook off.
MODDIR=${0%/*}
log() { /system/bin/log -t ddsod "$1"; }
sleep 8
last=$(pidof surfaceflinger); crashes=0; missing=0
i=0
while [ $i -lt 30 ]; do
  sleep 4; i=$((i+1))
  p=$(pidof surfaceflinger)
  if [ -z "$p" ]; then missing=$((missing+1)); else
    [ "$p" != "$last" ] && crashes=$((crashes+1)); last=$p; missing=0
  fi
  if [ $crashes -ge 3 ] && [ "$(getprop persist.ddsod.mode)" != "0" ]; then
    log "compositor crashed $crashes times, disabling hook"
    setprop persist.ddsod.mode 0
    crashes=0
  fi
  if [ $missing -ge 10 ]; then
    log "compositor not running, disabling module and rebooting"
    touch "$MODDIR/disable"; reboot
  fi
done
