# Telegyou Lite: оба APK ставятся и запускаются без падений. Вход в аккаунт на эмуляторе не проверить.
P=com.telegyou.lite.beta
fail=0
for f in out/*.apk; do
  echo "===== $f"
  adb uninstall $P >/dev/null 2>&1
  out=$(adb install "$f" 2>&1); echo "$out" | tail -1
  echo "$out" | grep -q Success || fail=1
  adb logcat -c
  adb shell monkey -p $P -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
  sleep 40
  pid=$(adb shell pidof $P)
  echo "pid: $pid"
  [ -z "$pid" ] && fail=1
  if adb logcat -d | grep -E "FATAL EXCEPTION|AndroidRuntime: Process: $P"; then
    adb logcat -d | grep -A30 "FATAL EXCEPTION" | head -60
    fail=1
  fi
  adb shell screencap -p /sdcard/s.png && adb pull /sdcard/s.png s.png >/dev/null
  echo "SHOT $(basename "$f") $(base64 -w0 s.png)"
done
exit $fail
