#!/system/bin/sh
M=$(dirname "$0")
D=/data/adb/ddsod
umask 077
mkdir -p "$D" || exit 1
set -f
fail() { echo "$1" >&2; exit 1; }
valid() {
  case "$1" in ''|*[!0-9]*|0?*|????*) return 1;; esac
  [ "$1" -le 115 ]
}
pid=$(getprop init.svc_debug_pid.surfaceflinger)
[ -n "$pid" ] && grep -q libddsod.so /proc/"$pid"/maps || fail "未加载补偿库"
[ "$(getprop debug.ddsod.armed)" = 1 ] && [ "$(getprop debug.sf.disable_client_composition_cache)" = 1 ] || fail "启动配置未就绪"
op=$1
if [ "$op" = restore ]; then
  if [ -s "$D/profile" ]; then
    set -- set $(cat "$D/profile")
  elif [ -s "$M/settings" ]; then
    set -- save $(cat "$M/settings") 0
    op=save
  else
    set -- set 0 75 75 0
  fi
fi
case "$op" in
restore|save|set)
  [ $# = 5 ] || fail "参数数量错误"
  case "$5" in 0|1) ;; *) fail "语言参数错误";; esac
  case "$2" in 0|1) ;; *) fail "开关参数错误";; esac
  valid "$3" && valid "$4" || fail "强度超出范围"
  m=1
  if [ "$2" = 1 ] && [ $(($3+$4)) -gt 0 ]; then m=3; fi
  n=$(($3*1000+$4))
  setprop debug.ddsod.levels "$n" && setprop debug.ddsod.mode "$m" || fail "属性写入失败"
  [ "$(getprop debug.ddsod.levels)" = "$n" ] && [ "$(getprop debug.ddsod.mode)" = "$m" ] || fail "读取不一致"
  if [ "$op" = save ]; then
    echo "$2 $3 $4 $5" > "$D/profile.$$" && mv "$D/profile.$$" "$D/profile" || fail "保存失败"
  fi
  echo "$2 $3 $4 $5";;
*) fail "未知操作";;
esac
