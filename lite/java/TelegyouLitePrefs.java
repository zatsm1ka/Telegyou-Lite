package org.telegram.messenger;

import android.content.Context;
import android.content.SharedPreferences;

import java.util.ArrayList;
import java.util.Collections;

/** Telegyou Lite: the mod's own switches. Cheap to read: they are asked from drawing and networking code. */
public final class TelegyouLitePrefs {
    public static final int SHAPE_WAVE = 0, SHAPE_CIRCLE = 1, SHAPE_SQUARE = 2;
    /** Kinds of bottom tabs. Chats and Settings can be moved but never hidden. */
    public static final int CHATS = 0, CONTACTS = 1, CALLS = 2, SETTINGS = 3, PROFILE = 4, TABS = 5;
    /** Positions of hidden tabs start here, so no pager page ever matches them. */
    private static final int HIDDEN = 10;

    private static volatile boolean loaded, turbo, autoTurbo, badNet, saver, hideText, noScreens, hideRecents, calls, stickers, voice, labels;
    private static volatile long powerChecked;
    private static volatile boolean powerSave;
    private static volatile int shape;
    private static volatile int[] positions;
    private static volatile long wifiChecked;
    private static volatile boolean wifi;
    private static DownloadController.Preset photosOnly, nothing;

    private TelegyouLitePrefs() {}

    public static SharedPreferences prefs() {
        return ApplicationLoader.applicationContext.getSharedPreferences("telegyou_lite", Context.MODE_PRIVATE);
    }

    private static void load() {
        if (loaded || ApplicationLoader.applicationContext == null) return;
        reload();
    }

    public static synchronized void reload() {
        SharedPreferences p = prefs();
        turbo = p.getBoolean("turbo", false);
        autoTurbo = p.getBoolean("auto_turbo", true);
        badNet = p.getBoolean("bad_net", false);
        saver = p.getBoolean("saver", false);
        hideText = p.getBoolean("hide_text", true);
        noScreens = p.getBoolean("no_screens", false);
        hideRecents = p.getBoolean("hide_recents", false);
        calls = p.getBoolean("confirm_calls", true);
        stickers = p.getBoolean("confirm_stickers", false);
        voice = p.getBoolean("confirm_voice", false);
        labels = p.getBoolean("tab_labels", true);
        shape = p.getInt("avatar_shape", SHAPE_WAVE);
        loaded = true;
    }

    public static void set(String key, boolean value) {
        prefs().edit().putBoolean(key, value).apply();
        reload();
    }

    public static void set(String key, int value) {
        prefs().edit().putInt(key, value).apply();
        reload();
    }

    /** The switch itself, for the settings screen. */
    public static boolean turboSetting() { load(); return turbo; }
    public static boolean autoTurbo() { load(); return autoTurbo; }
    public static boolean badNet() { load(); return badNet; }

    /** In effect now: switched on, or the phone saves battery and the automatic turbo is allowed. */
    public static boolean turbo() {
        load();
        return turbo || autoTurbo && powerSave();
    }

    /** Asked from drawing code, so the system is asked once in a few seconds. */
    private static boolean powerSave() {
        long now = android.os.SystemClock.elapsedRealtime();
        if (powerChecked == 0 || now - powerChecked > 5000) {
            powerChecked = now;
            try {
                android.os.PowerManager pm = (android.os.PowerManager) ApplicationLoader.applicationContext.getSystemService(Context.POWER_SERVICE);
                powerSave = pm != null && pm.isPowerSaveMode();
            } catch (Throwable e) {
                powerSave = false;
            }
        }
        return powerSave;
    }
    public static boolean saver() { load(); return saver; }
    public static boolean hideText() { load(); return hideText; }
    public static boolean noScreens() { load(); return noScreens; }
    public static boolean hideRecents() { load(); return hideRecents; }
    public static boolean confirmCalls() { load(); return calls; }
    public static boolean confirmStickers() { load(); return stickers; }
    public static boolean confirmVoice() { load(); return voice; }
    public static boolean tabLabels() { load(); return labels; }
    public static int avatarShape() { load(); return shape; }

    // --- Cache

    /** Megabytes, 0 when off. */
    public static int cacheLimit() { return prefs().getInt("cache_limit_mb", 0); }

    public static void setCacheLimit(int mb) {
        prefs().edit().putInt("cache_limit_mb", mb).apply();
        if (mb > 0) {
            SharedConfig.lastKeepMediaCheckTime = 0;
            AutoDeleteMediaTask.run();
        }
    }

    public static int cacheCheckSeconds() { return cacheLimit() > 0 ? 6 * 60 * 60 : 24 * 60 * 60; }

    // --- Old media: Telegram's own keep-media setting, the same for private chats, groups and channels

    public static final int KEEP_TELEGRAM = 0, KEEP_WEEK = 1, KEEP_MONTH = 2;

    public static int keepMedia() { return prefs().getInt("keep_media", KEEP_TELEGRAM); }

    public static void setKeepMedia(int choice) {
        prefs().edit().putInt("keep_media", choice).apply();
        for (int account = 0; account < UserConfig.MAX_ACCOUNT_COUNT; account++) {
            if (!UserConfig.getInstance(account).isClientActivated()) continue;
            CacheByChatsController c = MessagesController.getInstance(account).getCacheByChatsController();
            for (int type = CacheByChatsController.KEEP_MEDIA_TYPE_USER; type <= CacheByChatsController.KEEP_MEDIA_TYPE_CHANNEL; type++) {
                c.setKeepMedia(type, choice == KEEP_WEEK ? CacheByChatsController.KEEP_MEDIA_ONE_WEEK
                        : choice == KEEP_MONTH ? CacheByChatsController.KEEP_MEDIA_ONE_MONTH : CacheByChatsController.getDefault(type));
            }
        }
        if (choice != KEEP_TELEGRAM) {
            SharedConfig.lastKeepMediaCheckTime = 0;
            AutoDeleteMediaTask.run();
        }
    }

    // --- Traffic

    /** Saver is on and the phone is not on Wi-Fi. The network is asked once in a few seconds. */
    public static boolean saverNow() {
        if (badNet()) return true;
        if (!saver()) return false;
        long now = android.os.SystemClock.elapsedRealtime();
        if (wifiChecked == 0 || now - wifiChecked > 5000) {
            wifiChecked = now;
            wifi = ApplicationLoader.isConnectedToWiFi();
        }
        return !wifi;
    }

    /** Bad internet: nothing loads by itself, every photo, video, file and voice message waits for a tap. */
    public static synchronized DownloadController.Preset nothing() {
        if (nothing == null) {
            nothing = new DownloadController.Preset(new int[]{0, 0, 0, 0}, 0, 0, 0, false, false, false, false, 50, false);
        }
        return nothing;
    }

    /** Photos up to 1 MB; videos, files and preloading wait for a tap. */
    public static synchronized DownloadController.Preset photosOnly(boolean enabled) {
        int photo = DownloadController.AUTODOWNLOAD_TYPE_PHOTO;
        if (photosOnly == null) {
            photosOnly = new DownloadController.Preset(new int[]{photo, photo, photo, photo},
                    1024 * 1024, 0, 0, false, false, true, true, 50, false);
        }
        photosOnly.enabled = enabled;
        return photosOnly;
    }

    // --- Bottom tabs. Applied once per process: a running pager must not change its page numbers.

    public static ArrayList<Integer> tabOrder() {
        ArrayList<Integer> order = new ArrayList<>();
        for (String part : prefs().getString("tab_order", "0,1,2,3,4").split(",")) {
            int kind = Utilities.parseInt(part);
            if (kind >= 0 && kind < TABS && !order.contains(kind)) order.add(kind);
        }
        for (int kind = 0; kind < TABS; kind++) if (!order.contains(kind)) order.add(kind);
        return order;
    }

    public static boolean canHide(int kind) { return kind != CHATS && kind != SETTINGS; }

    public static boolean isTabHidden(int kind) {
        return canHide(kind) && prefs().getBoolean("tab_hidden_" + kind, false);
    }

    public static void setTabHidden(int kind, boolean hidden) {
        prefs().edit().putBoolean("tab_hidden_" + kind, hidden).apply();
    }

    public static void moveTab(int kind, int by) {
        ArrayList<Integer> order = tabOrder();
        int from = order.indexOf(kind), to = from + by;
        if (to < 0 || to >= order.size()) return;
        Collections.swap(order, from, to);
        setTabOrder(order);
    }

    public static void setTabOrder(ArrayList<Integer> order) {
        StringBuilder sb = new StringBuilder();
        for (int k : order) sb.append(sb.length() == 0 ? "" : ",").append(k);
        prefs().edit().putString("tab_order", sb.toString()).apply();
    }

    private static int[] positions() {
        int[] p = positions;
        if (p == null) {
            p = new int[TABS + 1];
            int next = 0;
            for (int kind : tabOrder()) p[kind] = isTabHidden(kind) ? HIDDEN + kind : next++;
            p[TABS] = next;
            positions = p;
        }
        return p;
    }

    public static int tabPosition(int kind) { return positions()[kind]; }
    public static int tabCount() { return positions()[TABS]; }
    public static boolean tabShown(int kind) { return tabPosition(kind) < HIDDEN; }

    /** MainTabsActivity's six tab views (chats, news, contacts, calls, settings, profile) in the order of their pages. */
    public static int[] tabViewOrder() {
        int[][] views = {{0}, {1, 2}, {3}, {4}, {5}};
        int[] out = new int[6];
        int n = 0;
        for (int kind : tabOrder()) for (int view : views[kind]) out[n++] = view;
        return out;
    }
}
