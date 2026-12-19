#!/system/bin/sh
M=$(dirname "$0")
P=io.toko.ddsod
F=/data/user/0/$P/files
set -f
initial=$(sh "$M/control.sh" restore) || exit 1
if ! dumpsys package "$P" | grep -q 'versionCode=1000 '; then
  apk=$M/panel.apk
  cat "$apk" | pm install -r -S "$(wc -c < "$apk")" || exit 2
fi
token=$(tr -d '-' </proc/sys/kernel/random/uuid)
am force-stop "$P"
am start -W --display 0 -n "$P/.Panel" --es token "$token" --es initial "$initial" | grep -q 'Status: ok' || exit 3
last=0
count=0
ended=""
while [ "$ended" != "$token" ]; do
  sleep 0.08
  if [ -f "$F/closed" ] && [ ! -L "$F/closed" ]; then
    read -r ended < "$F/closed"
  fi
  count=$((count+1))
  if [ $((count%25)) = 0 ]; then pidof "$P" >/dev/null || break; fi
  [ -f "$F/event" ] && [ ! -L "$F/event" ] || continue
  read -r id n op on top bottom lang < "$F/event" || continue
  [ "$id" = "$token" ] || continue
  case "$n" in ''|*[!0-9]*) continue;; esac
  [ "$n" -gt "$last" ] || continue
  last=$n
  case "$op" in save|set) ;; *) continue;; esac
  ok=false
  sh "$M/control.sh" "$op" "$on" "$top" "$bottom" "$lang" >/dev/null && ok=true
  if [ "$op" = save ] || [ "$ok" = false ]; then
    am broadcast -a io.toko.ddsod.ACK -p "$P" --es token "$token" --ei n "$n" --ez ok "$ok" >/dev/null
  fi
done
sh "$M/control.sh" restore >/dev/null
# Close only the foreground KernelSU WebUI after the panel has returned.
sleep 0.25
if dumpsys window displays | grep 'mCurrentFocus=' | grep -Fq 'com.rifsxd.ksunext/com.rifsxd.ksunext.ui.webui.WebUIActivity'; then
  input -d 0 keyevent KEYCODE_BACK
fi
exit 0
