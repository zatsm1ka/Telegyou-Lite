"""Telegyou Lite 1.1: фото без нехватки памяти и свой цвет. Вызывается из lite/apply.py."""


def run(ROOT, LITE, esc, fail, edit):
    # --- Поворот и обрезка фото. Telegram рисовал обрезанную копию в полный размер фото,
    # а потом всё равно уменьшал её для отправки. На телефоне с 2 ГБ памяти этого могло не хватить.
    edit("ui/PhotoViewer.java", [
        ("            fw *= cropState.cropPw;\n"
         "            fh *= cropState.cropPh;\n"
         "            Bitmap canvasBitmap = Bitmap.createBitmap(fw, fh, Bitmap.Config.ARGB_8888);\n",
         "            fw *= cropState.cropPw;\n"
         "            fh *= cropState.cropPh;\n"
         "            // telegyou-lite: no larger than the photo that is sent, and smaller still when memory is short\n"
         "            float liteScale = org.telegram.ui.TelegyouLiteTools.cropScale(fw, fh);\n"
         "            Bitmap canvasBitmap = null;\n"
         "            for (int liteTry = 0; canvasBitmap == null; liteTry++) {\n"
         "                try {\n"
         "                    canvasBitmap = Bitmap.createBitmap(Math.max(1, Math.round(fw * liteScale)), Math.max(1, Math.round(fh * liteScale)), Bitmap.Config.ARGB_8888);\n"
         "                } catch (OutOfMemoryError e) {\n"
         "                    if (liteTry >= 2) throw e;\n"
         "                    liteScale /= 2f;\n"
         "                }\n"
         "            }\n", 1),
        ("            matrix.postTranslate(fw / 2, fh / 2);\n"
         "            Canvas canvas = new Canvas(canvasBitmap);\n",
         "            matrix.postTranslate(fw / 2, fh / 2);\n"
         "            matrix.postScale(liteScale, liteScale);\n"
         "            Canvas canvas = new Canvas(canvasBitmap);\n", 1)])

    # --- Описание в профиле: затухание текста внизу было цвета фона страницы, а не карточки,
    # и под каждым описанием рисовалась тёмная полоса
    M = "org.telegram.messenger."
    DESIGN = "org.telegram.messenger.TelegyouLite.ON && " + M + "TelegyouExpressive.design()"
    FADE = M + "TelegyouTones.listCard(resourcesProvider, Theme.getColor(Theme.key_windowBackgroundWhite, resourcesProvider))"
    edit("ui/Cells/AboutLinkCell.java", [
        ("        ThemeBind.drawableColorFilter(this, shadowDrawable, Theme.key_windowBackgroundWhite, resourcesProvider, PorterDuff.Mode.SRC_ATOP);\n",
         "        if (%s) {\n"
         "            shadowDrawable.setColorFilter(new PorterDuffColorFilter(%s, PorterDuff.Mode.SRC_ATOP));\n"
         "        } else {\n"
         "            ThemeBind.drawableColorFilter(this, shadowDrawable, Theme.key_windowBackgroundWhite, resourcesProvider, PorterDuff.Mode.SRC_ATOP);\n"
         "        }\n" % (DESIGN, FADE), 1),
        ("        ThemeBind.drawableColorFilter(this, showMoreBackgroundDrawable, Theme.key_windowBackgroundWhite, resourcesProvider, PorterDuff.Mode.MULTIPLY);\n",
         "        if (%s) {\n"
         "            showMoreBackgroundDrawable.setColorFilter(new PorterDuffColorFilter(%s, PorterDuff.Mode.MULTIPLY));\n"
         "        } else {\n"
         "            ThemeBind.drawableColorFilter(this, showMoreBackgroundDrawable, Theme.key_windowBackgroundWhite, resourcesProvider, PorterDuff.Mode.MULTIPLY);\n"
         "        }\n" % (DESIGN, FADE), 1),
        ("            backgroundPaint.setColor(Theme.getColor(Theme.key_windowBackgroundWhite, resourcesProvider));\n        } catch (Exception e) {",
         "            backgroundPaint.setColor(Theme.getColor(Theme.key_windowBackgroundWhite, resourcesProvider));\n"
         "            if (%s) {\n"
         "                int fade = %s;\n"
         "                if (bottomShadow != null && bottomShadow.getBackground() != null) bottomShadow.getBackground().setColorFilter(new PorterDuffColorFilter(fade, PorterDuff.Mode.SRC_ATOP));\n"
         "                if (showMoreBackgroundDrawable != null) showMoreBackgroundDrawable.setColorFilter(new PorterDuffColorFilter(fade, PorterDuff.Mode.MULTIPLY));\n"
         "            }\n"
         "        } catch (Exception e) {" % (DESIGN, FADE), 1)])

    # --- Свой оттенок и возврат к цветам обоев
    edit("messenger/TelegyouTheme.java", [
        ('            prefs().edit().putInt("accent", clamp(i, ACCENTS.length)).putBoolean("accent_auto", false).apply();',
         '            prefs().edit().putInt("accent", clamp(i, ACCENTS.length)).putBoolean("accent_auto", false).remove("accent_custom").apply();', 1),
        ("        return accentAuto() ? autoAccent() : ACCENTS[accentIndex()];\n",
         "        if (accentAuto()) return autoAccent();\n"
         "        return hasCustomAccent() ? prefs().getInt(\"accent_custom\", ACCENTS[0]) : ACCENTS[accentIndex()];\n", 1),
        ("    public static int accent2() {\n",
         "    public static boolean hasCustomAccent() {\n"
         "        try {\n"
         "            return prefs().contains(\"accent_custom\");\n"
         "        } catch (Throwable t) {\n"
         "            return false;\n"
         "        }\n"
         "    }\n\n"
         "    /** Bright enough for a dark theme, deep enough for a light one. */\n"
         "    public static int hueColor(int hue) {\n"
         "        return Color.HSVToColor(new float[]{((hue % 360) + 360) % 360, 0.62f, 0.92f});\n"
         "    }\n\n"
         "    public static void setAccentCustom(int color) {\n"
         "        try {\n"
         "            prefs().edit().putInt(\"accent_custom\", color | 0xFF000000).putBoolean(\"accent_auto\", false).apply();\n"
         "        } catch (Throwable ignored) {\n"
         "        }\n"
         "        version++;\n"
         "        TelegyouDesignSwitch.version++;\n"
         "    }\n\n"
         "    public static int accent2() {\n", 1)])

    L = "TelegyouLang.t("
    wall = esc("Цвета обоев")
    auto = esc("Автоматически")
    own = esc("Свой оттенок")
    edit("ui/TelegyouLookFragment.java", [
        ("        boolean sel = !TelegyouTheme.accentAuto() && index == TelegyouTheme.accentIndex();",
         "        boolean sel = !TelegyouTheme.accentAuto() && !TelegyouTheme.hasCustomAccent() && index == TelegyouTheme.accentIndex();", 1),
        ("        colors.addView(grid(c, 3, TelegyouTheme.ACCENTS.length, false));\n",
         "        colors.addView(grid(c, 3, TelegyouTheme.ACCENTS.length, false));\n"
         "        colors.addView(TelegyouUi.divider(c));\n"
         "        colors.addView(TelegyouUi.arrowRow(c, %s\"%s\"), TelegyouTheme.accentAuto() ? \"\\u2713\" : \"\", () -> {\n"
         "            TelegyouTheme.setAccentAuto(true);\n"
         "            apply();\n"
         "        }));\n"
         "        colors.addView(TelegyouUi.divider(c));\n"
         "        colors.addView(TelegyouUi.arrowRow(c, %s\"%s\"), !TelegyouTheme.accentAuto() && TelegyouTheme.hasCustomAccent() ? \"\\u2713\" : \"\", this::pickHue));\n"
         % (L, "\" + (android.os.Build.VERSION.SDK_INT >= 31 ? \"%s\" : \"%s\") + \"" % (wall, auto), L, own), 1),
        ("    private TextView themeButton(Context c, String label, final int mode) {\n",
         "    private void pickHue() {\n"
         "        final Context c = getParentActivity();\n"
         "        if (c == null) return;\n"
         "        float[] hsv = new float[3];\n"
         "        Color.colorToHSV(TelegyouTheme.accent(), hsv);\n"
         "        final int[] hue = {Math.round(hsv[0]) %% 360};\n"
         "        LinearLayout box = new LinearLayout(c);\n"
         "        box.setOrientation(LinearLayout.VERTICAL);\n"
         "        box.setPadding(TelegyouUi.dp(24), TelegyouUi.dp(8), TelegyouUi.dp(24), TelegyouUi.dp(4));\n"
         "        final GradientDrawable swatch = new GradientDrawable();\n"
         "        swatch.setCornerRadius(TelegyouUi.dp(20));\n"
         "        swatch.setColor(TelegyouTheme.hueColor(hue[0]));\n"
         "        View preview = new View(c);\n"
         "        preview.setBackground(swatch);\n"
         "        box.addView(preview, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, TelegyouUi.dp(56)));\n"
         "        int[] rainbow = new int[7];\n"
         "        for (int i = 0; i < rainbow.length; i++) rainbow[i] = TelegyouTheme.hueColor(i * 60);\n"
         "        GradientDrawable strip = new GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT, rainbow);\n"
         "        strip.setCornerRadius(TelegyouUi.dp(4));\n"
         "        View stripView = new View(c);\n"
         "        stripView.setBackground(strip);\n"
         "        LinearLayout.LayoutParams sp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, TelegyouUi.dp(8));\n"
         "        sp.topMargin = TelegyouUi.dp(18);\n"
         "        sp.leftMargin = sp.rightMargin = TelegyouUi.dp(16);\n"
         "        box.addView(stripView, sp);\n"
         "        android.widget.SeekBar bar = new android.widget.SeekBar(c);\n"
         "        bar.setMax(359);\n"
         "        bar.setProgress(hue[0]);\n"
         "        bar.setContentDescription(%s\"%s\"));\n"
         "        bar.setOnSeekBarChangeListener(new android.widget.SeekBar.OnSeekBarChangeListener() {\n"
         "            @Override public void onProgressChanged(android.widget.SeekBar s, int p, boolean user) {\n"
         "                hue[0] = p;\n"
         "                swatch.setColor(TelegyouTheme.hueColor(p));\n"
         "            }\n"
         "            @Override public void onStartTrackingTouch(android.widget.SeekBar s) {}\n"
         "            @Override public void onStopTrackingTouch(android.widget.SeekBar s) {}\n"
         "        });\n"
         "        box.addView(bar, TelegyouUi.matchWrap());\n"
         "        org.telegram.ui.ActionBar.AlertDialog.Builder b = new org.telegram.ui.ActionBar.AlertDialog.Builder(c);\n"
         "        b.setTitle(%s\"%s\"));\n"
         "        b.setView(box);\n"
         "        b.setPositiveButton(%s\"%s\"), (d, w) -> {\n"
         "            TelegyouTheme.setAccentCustom(TelegyouTheme.hueColor(hue[0]));\n"
         "            apply();\n"
         "        });\n"
         "        b.setNegativeButton(%s\"%s\"), null);\n"
         "        showDialog(b.create());\n"
         "    }\n\n"
         "    private TextView themeButton(Context c, String label, final int mode) {\n"
         % (L, own, L, own, L, esc("Готово"), L, esc("Отмена")), 1)])
