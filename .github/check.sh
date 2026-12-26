P=com.telegyou.lite.beta
echo "== new on clean device"; adb install new.apk; adb uninstall $P
echo "== old, then new on top"; adb install old.apk
adb shell monkey -p $P -c android.intent.category.LAUNCHER 1; sleep 15
adb install -r new.apk
adb logcat -c
adb shell monkey -p $P -c android.intent.category.LAUNCHER 1; sleep 25
echo "== pid: $(adb shell pidof $P)"
adb logcat -d | grep -E "AndroidRuntime|FATAL|PackageManager.*telegyou" | head -60
exit 0
