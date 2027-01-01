package org.telegram.messenger;

import android.content.res.Resources;
import android.graphics.Color;
import android.os.Build;

import androidx.core.graphics.ColorUtils;

import org.telegram.ui.ActionBar.Theme;

/**
 * Telegyou Lite: Material 3 tonal palettes. Tone is CIE L*, as in Material Design.
 * Android 12+ takes the system wallpaper palettes, older versions derive them from the chosen accent.
 */
public final class TelegyouTones {
    public static final int A1 = 0, A2 = 1, N1 = 2, N2 = 3;
    private static final String[] SYSTEM = {"system_accent1_500", "system_accent2_500", "system_neutral1_500", "system_neutral2_500"};
    private static final double[] CHROMA = {48, 16, 5, 8};

    private static final class Table {
        int version, mode;
        final double[] a = new double[4], b = new double[4];
        final int[] cache = new int[4 * 101];
    }

    private static volatile Table table;

    private TelegyouTones() {}

    private static Table table() {
        int version = TelegyouTheme.version;
        int mode = Resources.getSystem().getConfiguration().uiMode;
        Table t = table;
        if (t != null && t.version == version && t.mode == mode) return t;
        t = new Table();
        t.version = version;
        t.mode = mode;
        double[] lab = new double[3];
        int accent = TelegyouTheme.accent();
        boolean system = Build.VERSION.SDK_INT >= 31 && TelegyouTheme.accentAuto();
        for (int g = 0; g < 4; g++) {
            int seed = 0;
            if (system) {
                try {
                    Resources res = ApplicationLoader.applicationContext.getResources();
                    int id = res.getIdentifier(SYSTEM[g], "color", "android");
                    if (id != 0) seed = res.getColor(id, ApplicationLoader.applicationContext.getTheme());
                } catch (Throwable ignored) {
                }
            }
            ColorUtils.colorToLAB(seed != 0 ? seed : accent, lab);
            double chroma = Math.hypot(lab[1], lab[2]);
            double limit = seed != 0 ? 60 : CHROMA[g];
            double k = chroma > limit ? limit / chroma : 1;
            t.a[g] = lab[1] * k;
            t.b[g] = lab[2] * k;
        }
        if (ApplicationLoader.applicationContext != null) table = t;
        return t;
    }

    public static int get(int group, int tone) {
        Table t = table();
        int i = group * 101 + tone;
        int color = t.cache[i];
        if (color == 0) {
            // Less chroma near black and white keeps the hue inside sRGB.
            double k = tone >= 90 || tone <= 10 ? .55 : tone >= 80 || tone <= 20 ? .75 : 1;
            if (group >= N1) k = 1;
            color = ColorUtils.LABToColor(tone, t.a[group] * k, t.b[group] * k) | 0xFF000000;
            t.cache[i] = color;
        }
        return color;
    }

    public static int get(int group, boolean dark, int darkTone, int lightTone) {
        return get(group, dark ? darkTone : lightTone);
    }

    /** The background picked in the appearance settings, or 0. Everything above it stays tonal. */
    private static int custom(boolean dark) {
        return dark && TelegyouTheme.hasCustomBackground() ? TelegyouTheme.bgColor() : 0;
    }

    private static int or(int color, int fallback) { return color != 0 ? color : fallback; }

    private static volatile int customColor, customTone;

    /** A surface lying on the page. On a lighter custom background it goes up too, so it never merges with it. */
    private static int up(boolean dark, int darkTone, int lightTone) {
        int c = custom(dark);
        if (c == 0) return get(N1, dark, darkTone, lightTone);
        if (c != customColor) {
            customTone = (int) Math.round(116 * Math.cbrt(ColorUtils.calculateLuminance(c)) - 16);
            customColor = c;
        }
        return get(N1, Math.max(darkTone, Math.min(45, customTone + darkTone - 5)));
    }

    public static int page(boolean dark) { return or(custom(dark), get(N1, dark, 5, 94)); }
    public static int surface(boolean dark) { return or(custom(dark), get(N1, dark, 10, 98)); }
    public static int chat(boolean dark) { return or(custom(dark), get(N1, dark, 6, 96)); }
    public static int section(boolean dark) { return card(dark); }
    public static int card(boolean dark) { return up(dark, 16, 99); }
    public static int container(boolean dark) { return up(dark, 14, 94); }
    public static int containerHigh(boolean dark) { return up(dark, 17, 92); }
    /** Bars and round buttons over content: visible on pages, cards and dialogs alike. */
    public static int containerHighest(boolean dark) { return up(dark, 22, 89); }
    public static int inBubble(boolean dark) { return up(dark, 19, 100); }

    /** Cards of lists drawn by RecyclerListView. */
    public static int listCard(Theme.ResourcesProvider r, int fallback) {
        return TelegyouExpressive.design() ? card(r != null ? r.isDark() : Theme.isCurrentThemeDark()) : fallback;
    }
    public static int onSurface(boolean dark) { return get(N1, dark, 90, 10); }
    public static int onSurfaceVariant(boolean dark) { return get(N2, dark, 78, 32); }
    public static int primary(boolean dark) { return get(A1, dark, 80, 40); }
    public static int onPrimary(boolean dark) { return get(A1, dark, 20, 100); }
    public static int primaryContainer(boolean dark) { return get(A1, dark, 30, 90); }
    public static int onPrimaryContainer(boolean dark) { return get(A1, dark, 90, 10); }
    public static int secondaryContainer(boolean dark) { return get(A2, dark, 30, 86); }
    public static int onSecondaryContainer(boolean dark) { return get(A2, dark, 90, 10); }

    private static final int[] ACCENT_TEXT = {
            Theme.key_chats_actionMessage, Theme.key_chats_nameMessage, Theme.key_chats_nameMessage_threeLines,
            Theme.key_chats_attachMessage, Theme.key_windowBackgroundWhiteLinkText,
            Theme.key_windowBackgroundWhiteBlueText2, Theme.key_windowBackgroundWhiteBlueText3,
            Theme.key_windowBackgroundWhiteBlueText5, Theme.key_windowBackgroundWhiteBlueText6,
            Theme.key_windowBackgroundWhiteBlueText7, Theme.key_windowBackgroundWhiteBlueButton,
            Theme.key_windowBackgroundWhiteBlueIcon, Theme.key_windowBackgroundWhiteInputFieldActivated,
            Theme.key_dialogTextLink, Theme.key_dialogInputFieldActivated, Theme.key_progressCircle,
            Theme.key_undo_cancelColor, Theme.key_inappPlayerPlayPause, Theme.key_player_progress,
            Theme.key_dialogFloatingButton, Theme.key_chat_inLoader,
            Theme.key_telegram_color_dialogsLogo, Theme.key_telegram_color_text
    };
    private static final int[] QUIET_TEXT = {
            Theme.key_windowBackgroundWhiteGrayText3, Theme.key_windowBackgroundWhiteGrayText4,
            Theme.key_windowBackgroundWhiteGrayText5, Theme.key_windowBackgroundWhiteGrayText6,
            Theme.key_windowBackgroundWhiteGrayText7, Theme.key_windowBackgroundWhiteGrayText8,
            Theme.key_windowBackgroundWhiteHintText, Theme.key_dialogTextHint, Theme.key_dialogTextGray3,
            Theme.key_inappPlayerPerformer, Theme.key_inappPlayerClose, Theme.key_chats_pinnedIcon, Theme.key_chats_muteIcon
    };
    private static final int[] CALL_BAR = {
            Theme.key_returnToCallBackground, Theme.key_voipgroup_topPanelGreen1, Theme.key_voipgroup_topPanelGreen2,
            Theme.key_voipgroup_topPanelBlue1, Theme.key_voipgroup_topPanelBlue2
    };

    /** Keys Telegyou left on Telegram's own blue, green and grey. Never call Theme.getColor from here. */
    public static Integer override(int key, boolean dark) {
        for (int k : ACCENT_TEXT) if (k == key) return primary(dark);
        for (int k : QUIET_TEXT) if (k == key) return onSurfaceVariant(dark);
        for (int k : CALL_BAR) if (k == key) return primaryContainer(dark);
        if (key == Theme.key_returnToCallText) return onPrimaryContainer(dark);
        if (key == Theme.key_undo_background) return get(N1, dark, 22, 90);
        if (key == Theme.key_undo_infoColor || key == Theme.key_inappPlayerTitle) return onSurface(dark);
        if (key == Theme.key_inappPlayerBackground) return container(dark);
        if (key == Theme.key_dialogFloatingIcon || key == Theme.key_chat_inMediaIcon) return onPrimary(dark);
        return TelegyouChatTones.override(key, dark);
    }
}
