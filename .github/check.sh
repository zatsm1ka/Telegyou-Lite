P=com.telegyou.lite.beta
echo "== A new on clean device"; adb install new.apk 2>&1
adb uninstall $P
echo "== B old"; adb install old.apk 2>&1
adb shell monkey -p $P -c android.intent.category.LAUNCHER 1 2>&1 | tail -1; sleep 20
adb logcat -c
echo "== C new on top"; adb install -r new.apk 2>&1
adb logcat -d | grep -iE "PackageManager|PackageParser|installd|PackageInstaller" | tail -30
adb logcat -c
adb shell monkey -p $P -c android.intent.category.LAUNCHER 1 2>&1 | tail -1; sleep 30
echo "== pid: $(adb shell pidof $P)"
adb logcat -d | grep -E "AndroidRuntime|FATAL" | head -60
adb shell screencap -p /sdcard/s.png; adb pull /sdcard/s.png s.png
exit 0
