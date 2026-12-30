package org.telegram.ui;

import android.app.Activity;
import android.app.ActivityManager;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import android.view.View;
import android.widget.Toast;

import org.json.JSONArray;
import org.json.JSONObject;
import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.ApplicationLoader;
import org.telegram.messenger.BuildVars;
import org.telegram.messenger.FileLog;
import org.telegram.messenger.LiteMode;
import org.telegram.messenger.SharedConfig;
import org.telegram.messenger.TelegyouLang;
import org.telegram.messenger.TelegyouLitePrefs;
import org.telegram.messenger.UserConfig;
import org.telegram.messenger.Utilities;
import org.telegram.messenger.browser.Browser;
import org.telegram.ui.ActionBar.AlertDialog;
import org.telegram.ui.ActionBar.Theme;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Iterator;
import java.util.Map;
import java.util.Set;

/** Telegyou Lite: updates, settings transfer, confirmations and the first launch. */
public final class TelegyouLiteTools {
    private static final String LATEST = "https://api.github.com/repos/zatsm1ka/Telegyou-Lite/releases/latest";
    private static final String PAGE = "https://github.com/zatsm1ka/Telegyou-Lite/releases/latest";
    private static final int MAX_FILE = 256 * 1024;
    /** Looks and switches only: no account data, no proxies, no typing history. */
    private static final String[] FILES = {"telegyou_lite", "telegyou_theme", "telegyou_colors", "telegyou_style", "telegyou_black"};
    private static final Set<String> SKIP = new HashSet<>(Arrays.asList("streak", "best", "total", "version",
            "first_day", "last_day", "update_checked", "update_skipped", "welcome_done", "news_seen"));
    private static final String CHANNEL = "https://t.me/zatsm1kachannel";
    /** The original mod, by faermeng-design and daniilaivazyanwww-jpg. */
    public static final String TELEGYOU = "https://t.me/telegyoumod";
    /** Shown once after an update. Keep it short: three or four lines. */
    private static final String NEWS = "• Поворот фото больше не съедает память\n"
            + "• Нет тёмной полосы под описанием в профилях\n"
            + "• Свой цвет: любой оттенок или цвета обоев\n"
            + "• «Плохой интернет» и автоочистка старых медиа\n"
            + "• «Турбо» само включается при экономии заряда\n"
            + "• «Сообщить о баге» в настройках Telegyou Lite";

    /** SHA-256 of the zatsm1ka signing certificate. The same value is published in README.md. */
    private static final String CERT = "0f66139560c8965a3a1c69df71e7c4c2b8790f2ca227d5f6f6da8f56dd727742";
    private static boolean fakeWarned;

    private static long callAllowedUntil;
    private static boolean checking;

    private TelegyouLiteTools() {}

    static String t(String s) { return TelegyouLang.t(s); }

    static void toast(String s) {
        Toast.makeText(ApplicationLoader.applicationContext, t(s), Toast.LENGTH_LONG).show();
    }

    // --- Confirmations

    /** Returns true when the call has to wait for an answer. The permission dialog after a yes does not ask again. */
    public static boolean holdCall(Activity activity, boolean video, Runnable call) {
        if (activity == null || !TelegyouLitePrefs.confirmCalls()) return false;
        long now = android.os.SystemClock.elapsedRealtime();
        if (now < callAllowedUntil) return false;
        ask(activity, video ? "Начать видеозвонок?" : "Позвонить?", null, "Позвонить", () -> {
            callAllowedUntil = android.os.SystemClock.elapsedRealtime() + 30_000;
            call.run();
        });
        return true;
    }

    public static void ask(Context context, String title, String message, String ok, Runnable run) {
        try {
            AlertDialog.Builder b = new AlertDialog.Builder(context);
            b.setTitle(t(title));
            if (message != null) b.setMessage(t(message));
            b.setPositiveButton(t(ok), (dialog, which) -> run.run());
            b.setNegativeButton(t("Отмена"), null);
            b.show();
        } catch (Throwable e) {
            FileLog.e(e);
        }
    }

    // --- Genuine build: a repack is always signed with another key

    /** Stops lazy repacks only: whoever edits the code can remove it, so README and the channel say how to check the file. */
    @SuppressWarnings("deprecation")
    public static boolean official() {
        try {
            Context c = ApplicationLoader.applicationContext;
            android.content.pm.Signature[] s = c.getPackageManager()
                    .getPackageInfo(c.getPackageName(), android.content.pm.PackageManager.GET_SIGNATURES).signatures;
            if (s == null || s.length != 1) return false;
            byte[] sum = java.security.MessageDigest.getInstance("SHA-256").digest(s[0].toByteArray());
            return CERT.equalsIgnoreCase(Utilities.bytesToHex(sum));
        } catch (Throwable e) {
            FileLog.e(e);
            return true; // the check itself failed: do not scare the owner of a genuine build
        }
    }

    /** Before the login screen too: that is where a fake would steal the account. */
    private static void warnFake(Activity activity) {
        if (fakeWarned || official()) return;
        fakeWarned = true;
        AndroidUtilities.runOnUIThread(() -> {
            if (activity.isFinishing() || activity.isDestroyed()) return;
            ask(activity, "Неофициальная сборка", "Этот файл подписан не zatsm1ka: его могли изменить. Не вводи здесь номер и код Telegram.\n\nНастоящая версия есть только на GitHub zatsm1ka и в канале @zatsm1kachannel.",
                    "Скачать настоящую", () -> Browser.openUrl(activity, PAGE));
        }, 600);
    }

    // --- First launch and daily checks

    public static void onResume(Activity activity) {
        warnFake(activity);
        if (!UserConfig.getInstance(UserConfig.selectedAccount).isClientActivated()) return;
        AndroidUtilities.runOnUIThread(() -> {
            if (activity.isFinishing() || activity.isDestroyed()
                    || SharedConfig.isWaitingForPasscodeEnter || AndroidUtilities.needShowPasscode()) return;
            if (!welcome(activity) && !news(activity)) checkUpdate(activity, false);
        }, 2500);
    }

    private static boolean welcome(Activity activity) {
        SharedPreferences p = TelegyouLitePrefs.prefs();
        if (p.getBoolean("welcome_done", false)) return false;
        // a new install has nothing to compare with, so the news are not shown to it
        p.edit().putBoolean("welcome_done", true).putString("news_seen", BuildVars.BUILD_VERSION_STRING).apply();
        ActivityManager.MemoryInfo info = new ActivityManager.MemoryInfo();
        ((ActivityManager) activity.getSystemService(Context.ACTIVITY_SERVICE)).getMemoryInfo(info);
        if (TelegyouLitePrefs.turboSetting() || info.totalMem > 3300L * 1024 * 1024) return false;
        ask(activity, "Включить «Турбо»?", "На этом телефоне немного памяти. «Турбо» отключит анимации, превью камеры и автозагрузку видео и файлов. Выключить его можно в настройках Telegyou Lite.",
                "Включить", () -> TelegyouLitePrefs.set("turbo", true));
        return true;
    }

    // --- What's new, bug reports

    /** Once after an update; a returning user of 1.0.0 has no news_seen yet and sees it too. */
    private static boolean news(Activity activity) {
        SharedPreferences p = TelegyouLitePrefs.prefs();
        String now = BuildVars.BUILD_VERSION_STRING;
        if (now.equals(p.getString("news_seen", null))) return false;
        p.edit().putString("news_seen", now).apply();
        showNews(activity);
        return true;
    }

    public static void showNews(Activity activity) {
        try {
            AlertDialog.Builder b = new AlertDialog.Builder(activity);
            b.setTitle(t("Что нового в Telegyou Lite") + " " + BuildVars.BUILD_VERSION_STRING);
            b.setMessage(t(NEWS));
            b.setPositiveButton(t("Понятно"), null);
            b.show();
        } catch (Throwable e) {
            FileLog.e(e);
        }
    }

    /** Only what helps to find a bug: no account, no phone number, no chats. The text is shown before anything leaves. */
    public static String bugText() {
        ActivityManager.MemoryInfo info = new ActivityManager.MemoryInfo();
        try {
            ((ActivityManager) ApplicationLoader.applicationContext.getSystemService(Context.ACTIVITY_SERVICE)).getMemoryInfo(info);
        } catch (Throwable ignored) {
        }
        String abi = (android.os.Process.is64Bit() ? "arm64" : "arm32") + "/" + (android.os.Build.SUPPORTED_ABIS.length > 0 ? android.os.Build.SUPPORTED_ABIS[0] : "?");
        return "Telegyou Lite " + BuildVars.BUILD_VERSION_STRING + (official() ? "" : " (" + t("неофициальная") + ")") + "\n"
                + android.os.Build.MANUFACTURER + " " + android.os.Build.MODEL + ", " + abi + "\n"
                + "Android " + android.os.Build.VERSION.RELEASE + " (API " + android.os.Build.VERSION.SDK_INT + "), "
                + Math.round(info.totalMem / (1024f * 1024f * 1024f) * 10) / 10f + " " + t("ГБ памяти") + "\n"
                + t("Турбо") + ": " + (TelegyouLitePrefs.turbo() ? t("вкл.") : t("выкл.")) + "\n\n"
                + t("Что случилось:") + " ";
    }

    public static void reportBug(Activity activity) {
        final String text = bugText();
        try {
            AlertDialog.Builder b = new AlertDialog.Builder(activity);
            b.setTitle(t("Сообщить о баге"));
            b.setMessage(text + "\n\n" + t("Этот текст скопируется. Вставь его в комментарии в канале и допиши, что случилось. Номера и переписки в нём нет."));
            b.setPositiveButton(t("Скопировать и открыть канал"), (d, w) -> {
                AndroidUtilities.addToClipboard(text);
                Browser.openUrl(activity, CHANNEL);
            });
            b.setNegativeButton(t("Отмена"), null);
            b.show();
        } catch (Throwable e) {
            FileLog.e(e);
        }
    }

    // --- Photo editor

    /**
     * Scale of a cropped photo. Telegram drew the whole photo at full size before shrinking it for sending:
     * on a phone with 2 GB this could run out of memory, and the photo came out wrong or the send stalled.
     */
    public static float cropScale(int w, int h) {
        if (w <= 0 || h <= 0) return 1f;
        float s = Math.min(1f, AndroidUtilities.getPhotoSize(true) / (float) Math.max(w, h));
        Runtime rt = Runtime.getRuntime();
        long free = rt.maxMemory() - (rt.totalMemory() - rt.freeMemory());
        double need = 4.0 * w * h * s * s * 2; // the copy and room for the sending copies
        if (need > free && free > 0) s *= (float) Math.sqrt(free / need);
        return Math.max(.1f, s);
    }

    // --- Updates

    public static void checkUpdate(Activity activity, boolean manual) {
        SharedPreferences p = TelegyouLitePrefs.prefs();
        long now = System.currentTimeMillis();
        if (checking || !manual && (!p.getBoolean("updates", true)
                || Math.abs(now - p.getLong("update_checked", 0)) < 24 * 60 * 60 * 1000L)) return;
        checking = true;
        new Thread(() -> {
            String found = null;
            boolean ok = false, none = false;
            HttpURLConnection c = null;
            try {
                c = (HttpURLConnection) new URL(LATEST).openConnection();
                c.setConnectTimeout(8000);
                c.setReadTimeout(8000);
                c.setRequestProperty("Accept", "application/vnd.github+json");
                c.setRequestProperty("User-Agent", "Telegyou-Lite");
                int code = c.getResponseCode();
                none = code == 404; // no releases yet
                if (code == 200) {
                    try (InputStream in = c.getInputStream()) {
                        found = new JSONObject(new String(read(in), "UTF-8")).getString("tag_name");
                    }
                    ok = true;
                }
            } catch (Throwable e) {
                FileLog.e(e);
            } finally {
                if (c != null) c.disconnect();
            }
            final String tag = found;
            final boolean answered = ok || none;
            AndroidUtilities.runOnUIThread(() -> {
                checking = false;
                if (answered) p.edit().putLong("update_checked", System.currentTimeMillis()).apply();
                if (activity.isFinishing() || activity.isDestroyed()) return;
                if (tag != null && newer(tag, BuildVars.BUILD_VERSION_STRING)) {
                    if (!manual && tag.equals(p.getString("update_skipped", null))) return;
                    p.edit().putString("update_skipped", tag).apply();
                    String name = tag.replaceAll("[^0-9A-Za-z._-]", "");
                    ask(activity, "Вышла новая версия", "Telegyou Lite " + name, "Открыть", () -> Browser.openUrl(activity, PAGE));
                } else if (manual) {
                    toast(answered ? "У тебя последняя версия" : "Не удалось проверить обновления");
                }
            });
        }, "telegyou-lite-update").start();
    }

    static boolean newer(String tag, String current) {
        int[] a = numbers(tag), b = numbers(current);
        for (int i = 0; i < 3; i++) if (a[i] != b[i]) return a[i] > b[i];
        return false;
    }

    private static int[] numbers(String version) {
        int[] out = new int[3];
        String[] parts = version.replaceAll("[^0-9.]", "").split("\\.");
        for (int i = 0; i < 3 && i < parts.length; i++) out[i] = Utilities.parseInt(parts[i]);
        return out;
    }

    private static byte[] read(InputStream in) throws java.io.IOException {
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        byte[] buf = new byte[8192];
        int n;
        while ((n = in.read(buf)) > 0) {
            out.write(buf, 0, n);
            if (out.size() > MAX_FILE) throw new java.io.IOException("too large");
        }
        return out.toByteArray();
    }

    // --- Settings transfer

    public static void save(Uri uri) {
        Utilities.globalQueue.postRunnable(() -> {
            String result = "Настройки сохранены";
            try (OutputStream out = ApplicationLoader.applicationContext.getContentResolver().openOutputStream(uri)) {
                JSONObject files = new JSONObject();
                for (String name : FILES) {
                    JSONObject o = new JSONObject();
                    for (Map.Entry<String, ?> e : open(name).getAll().entrySet()) {
                        Object v = e.getValue();
                        if (SKIP.contains(e.getKey())) continue;
                        String type = v instanceof Boolean ? "b" : v instanceof Integer ? "i" : v instanceof Long ? "l"
                                : v instanceof Float ? "f" : v instanceof String ? "s" : null;
                        if (type != null) o.put(e.getKey(), new JSONArray().put(type).put(v instanceof Float ? ((Float) v).doubleValue() : v));
                    }
                    files.put(name, o);
                }
                JSONObject root = new JSONObject().put("app", "telegyou-lite").put("format", 1)
                        .put("effects", LiteMode.getValue(true)).put("files", files);
                out.write(root.toString(2).getBytes("UTF-8"));
            } catch (Throwable e) {
                FileLog.e(e);
                result = "Не удалось сохранить файл";
            }
            final String text = result;
            AndroidUtilities.runOnUIThread(() -> toast(text));
        });
    }

    /** Reads the whole file first and writes nothing unless it is a settings file of this app. */
    public static void restore(Activity activity, Uri uri) {
        Utilities.globalQueue.postRunnable(() -> {
            boolean ok = false;
            try (InputStream in = ApplicationLoader.applicationContext.getContentResolver().openInputStream(uri)) {
                JSONObject root = new JSONObject(new String(read(in), "UTF-8"));
                if (!"telegyou-lite".equals(root.optString("app")) || root.optInt("format") != 1) throw new IllegalArgumentException("not ours");
                JSONObject files = root.getJSONObject("files");
                for (String name : FILES) {
                    JSONObject o = files.optJSONObject(name);
                    if (o == null) continue;
                    SharedPreferences p = open(name);
                    Map<String, ?> now = p.getAll();
                    SharedPreferences.Editor e = p.edit();
                    for (Iterator<String> it = o.keys(); it.hasNext(); ) {
                        String key = it.next();
                        JSONArray v = o.getJSONArray(key);
                        if (SKIP.contains(key)) continue;
                        Object old = now.get(key);
                        switch (v.getString(0)) {
                            case "b": if (old == null || old instanceof Boolean) e.putBoolean(key, v.getBoolean(1)); break;
                            case "i": if (old == null || old instanceof Integer) e.putInt(key, v.getInt(1)); break;
                            case "l": if (old == null || old instanceof Long) e.putLong(key, v.getLong(1)); break;
                            case "f": if (old == null || old instanceof Float) e.putFloat(key, (float) v.getDouble(1)); break;
                            case "s": if (old == null || old instanceof String) e.putString(key, v.getString(1)); break;
                        }
                    }
                    e.commit();
                }
                if (root.has("effects")) LiteMode.setAllFlags(root.getInt("effects"));
                ok = true;
            } catch (Throwable e) {
                FileLog.e(e);
            }
            final boolean done = ok;
            AndroidUtilities.runOnUIThread(() -> {
                if (!done) toast("Это не файл настроек Telegyou Lite");
                else if (!activity.isFinishing()) askRestart(activity, "Настройки перенесены");
            });
        });
    }

    private static SharedPreferences open(String name) {
        return ApplicationLoader.applicationContext.getSharedPreferences(name, Context.MODE_PRIVATE);
    }

    // --- Light and dark theme

    public static final int LIGHT = 0, DARK = 1, SYSTEM = 2;

    /** -1 when night mode follows a schedule or the light sensor. */
    public static int themeMode() {
        if (Theme.selectedAutoNightType == Theme.AUTO_NIGHT_TYPE_SYSTEM) return SYSTEM;
        if (Theme.selectedAutoNightType != Theme.AUTO_NIGHT_TYPE_NONE) return -1;
        return Theme.isCurrentThemeDark() ? DARK : LIGHT;
    }

    public static void setThemeMode(int mode, View from) {
        Theme.selectedAutoNightType = mode == SYSTEM ? Theme.AUTO_NIGHT_TYPE_SYSTEM : Theme.AUTO_NIGHT_TYPE_NONE;
        Theme.saveAutoNightThemeConfig();
        Theme.cancelAutoNightThemeCallbacks();
        if (mode == SYSTEM) {
            Theme.checkAutoNightThemeConditions(true);
            return;
        }
        boolean dark = mode == DARK;
        // The day theme is the one that stays after a restart, so it has to match too.
        if (Theme.isCurrentThemeDark() == dark && Theme.getCurrentTheme().isDark() == dark) return;
        SharedPreferences p = ApplicationLoader.applicationContext.getSharedPreferences("themeconfig", Context.MODE_PRIVATE);
        Theme.ThemeInfo info = Theme.getTheme(p.getString(dark ? "lastDarkTheme" : "lastDayTheme", ""));
        if (info == null || info.isDark() != dark) info = Theme.getTheme(dark ? "Dark Blue" : "Blue");
        if (info != null) Theme.switchThemeWithReveal(info, false, -1, from);
    }

    public static void askRestart(Activity activity, String title) {
        ask(activity, title, "Чтобы всё применилось, приложение нужно перезапустить.", "Перезапустить", () -> {
            Intent i = activity.getPackageManager().getLaunchIntentForPackage(activity.getPackageName());
            if (i == null) return;
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
            activity.startActivity(i);
            AndroidUtilities.runOnUIThread(() -> Runtime.getRuntime().exit(0), 300);
        });
    }
}
