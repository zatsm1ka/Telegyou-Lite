package org.telegram.messenger;

import android.content.res.Resources;
import android.graphics.Color;
import android.os.Build;

import androidx.core.graphics.ColorUtils;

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

    public static int page(boolean dark) { return get(N1, dark, 5, 94); }
    public static int surface(boolean dark) { return get(N1, dark, 10, 98); }
    public static int container(boolean dark) { return get(N1, dark, 14, 94); }
    public static int containerHigh(boolean dark) { return get(N1, dark, 17, 92); }
    public static int onSurface(boolean dark) { return get(N1, dark, 90, 10); }
    public static int onSurfaceVariant(boolean dark) { return get(N2, dark, 78, 32); }
    public static int primary(boolean dark) { return get(A1, dark, 80, 40); }
    public static int onPrimary(boolean dark) { return get(A1, dark, 20, 100); }
    public static int primaryContainer(boolean dark) { return get(A1, dark, 30, 90); }
    public static int onPrimaryContainer(boolean dark) { return get(A1, dark, 90, 10); }
    public static int secondaryContainer(boolean dark) { return get(A2, dark, 30, 86); }
    public static int onSecondaryContainer(boolean dark) { return get(A2, dark, 90, 10); }
}
