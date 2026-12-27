"""Telegyou Lite: дизайн, звонки, иконка и подпись. Вызывается из lite/apply.py."""
import pathlib
import re
import shutil


def run(ROOT, LITE, esc, fail, edit, gate, cut):
    T = "org.telegram.messenger.TelegyouTones."
    EX = "messenger/TelegyouExpressive.java"
    for name in ("TelegyouTones.java", "TelegyouCookie.java"):
        shutil.copy("lite/java/" + name, ROOT / "messenger" / name)

    # --- Цвета: настоящие тональные палитры Material 3
    # Свой цвет фона меняет только подложку, остальное остаётся тональным.
    p = ROOT / EX
    s = p.read_text(encoding="utf-8")
    s = s.replace("public class TelegyouExpressive {\n",
                  "public class TelegyouExpressive {\n\n"
                  "    private static boolean tones(boolean isDark) {\n"
                  "        return TelegyouLite.ON;\n"
                  "    }\n", 1)
    for sig, ret in [
        ("int inputPanelBg(boolean isDark)", "containerHigh(isDark)"),
        ("int topPanelBg(boolean isDark)", "container(isDark)"),
        ("int chatSurface(boolean isDark)", "chat(isDark)"),
        ("int surface(boolean isDark)", "surface(isDark)"),
        ("int surfaceContainerLow(boolean isDark)", "section(isDark)"),
        ("int surfaceContainer(boolean isDark)", "container(isDark)"),
        ("int surfaceContainerHigh(boolean isDark)", "containerHigh(isDark)"),
        ("int primaryContainer(boolean isDark)", "primaryContainer(isDark)"),
        ("int secondaryContainer(boolean isDark)", "secondaryContainer(isDark)"),
        ("int onSurface(boolean isDark)", "onSurface(isDark)"),
        ("int onSurfaceVariant(boolean isDark)", "onSurfaceVariant(isDark)"),
        ("int primaryReadable(boolean isDark)", "primary(isDark)"),
        ("int cardColor()", "container(dark())"),
        ("int pinnedColor()", "containerHigh(dark())"),
        ("int unreadColor()", "get(TelegyouTones.N1, dark(), 20, 90)"),
    ]:
        head = " static " + sig + " {\n"
        if s.count(head) != 1:
            fail("Expressive: %s найден %d раз" % (sig, s.count(head)))
        d = "isDark" if "isDark" in sig else "dark()"
        s = s.replace(head, head + "        if (tones(%s)) return TelegyouTones.%s;\n" % (d, ret))
    # Пузыри: свой цвет пользователя по-прежнему важнее
    for name, key, ret in [("m3OutBubble", "OUT", "primaryContainer(isDark)"),
                           ("m3InBubble", "IN", "get(TelegyouTones.N1, isDark, 17, 100)")]:
        old = ("    private static int %s(boolean isDark) {\n"
               "        int custom = TelegyouColors.get(TelegyouColors.%s);\n"
               "        if (custom != 0) {\n            return custom;\n        }\n" % (name, key))
        if s.count(old) != 1:
            fail("Expressive: " + name)
        s = s.replace(old, old + "        if (tones(isDark)) return TelegyouTones.%s;\n" % ret)

    def sub(old, new, n=1):
        nonlocal s
        if s.count(old) != n:
            fail("Expressive: ожидалось %d, найдено %d: %s" % (n, s.count(old), old[:80]))
        s = s.replace(old, new)

    sub("        p.ready = ApplicationLoader.applicationContext != null;\n",
        "        if (tones(night)) {\n"
        "            p.primary = TelegyouTones.primary(night);\n"
        "            p.onPrimary = TelegyouTones.onPrimary(night);\n"
        "            p.secondary = TelegyouTones.containerHigh(night);\n"
        "            p.ink = TelegyouTones.onSurfaceVariant(night);\n"
        "        }\n"
        "        p.ready = ApplicationLoader.applicationContext != null;\n")
    sub("return design() ? TelegyouTheme.accent() :", "return design() ? m3Accent(dark()) :")
    sub("return design() ? TelegyouTheme.onAccent() :", "return design() ? onM3Accent(dark()) :")
    # Выбранная вкладка: спокойный secondaryContainer вместо почти белого primary
    sub("ColorUtils.blendARGB(p.secondary, p.primary, progress)",
        "ColorUtils.blendARGB(p.secondary, tones(dark()) ? TelegyouTones.secondaryContainer(dark()) : p.primary, progress)")
    sub("return ColorUtils.blendARGB(p.ink, p.onPrimary, progress);",
        "return ColorUtils.blendARGB(p.ink, tones(dark()) ? TelegyouTones.onSecondaryContainer(dark()) : p.onPrimary, progress);")
    sub("        if (key == Theme.key_windowBackgroundWhite) return surface(isDark);\n",
        "        if (tones(isDark)) {\n"
        "            if (key == Theme.key_windowBackgroundGray || key == Theme.key_graySection) return TelegyouTones.page(isDark);\n"
        "            if (key == Theme.key_chats_actionBackground) return TelegyouTones.primaryContainer(isDark);\n"
        "            if (key == Theme.key_chats_actionIcon) return TelegyouTones.onPrimaryContainer(isDark);\n"
        "        }\n"
        "        if (key == Theme.key_windowBackgroundWhite) return surface(isDark);\n")
    # Группа настроек: одна карточка с тонкими разрезами
    sub("        boolean d = dark();\n        float inset = AndroidUtilities.dp(4);\n",
        "        boolean d = dark();\n"
        "        if (tones(d)) {\n"
        "            COMP_PAINT.setStyle(Paint.Style.FILL);\n"
        "            COMP_PAINT.setColor(TelegyouTones.page(d));\n"
        "            canvas.drawRect(0, row.getHeight() - AndroidUtilities.dp(2), row.getWidth(), row.getHeight(), COMP_PAINT);\n"
        "            return;\n"
        "        }\n"
        "        float inset = AndroidUtilities.dp(4);\n")
    sub("        if (!isOverrideKey(key) || !design()) {\n            return null;\n",
        "        if (!isOverrideKey(key) || !design()) {\n"
        "            return tones(isDark) && design() ? TelegyouTones.override(key, isDark) : null;\n")
    p.write_text(s, encoding="utf-8")
    print("lite:", EX)

    # --- Экран настроек: тональные круглые значки, высота по тексту
    edit("ui/SettingsActivity.java", [
        ("addView(iconLayout, LayoutHelper.createLinear(28, 28, Gravity.CENTER_VERTICAL | Gravity.LEFT, mini ? 9 : 18, 0, 0, 0));",
         "addView(iconLayout, LayoutHelper.createLinear(mini ? 28 : 40, mini ? 28 : 40, Gravity.CENTER_VERTICAL | Gravity.LEFT, mini ? 9 : 16, 0, 0, 0));", 1),
        ("addView(iconLayout, LayoutHelper.createLinear(28, 28, Gravity.CENTER_VERTICAL | Gravity.RIGHT, 0, 0, mini ? 9 : 18, 0));",
         "addView(iconLayout, LayoutHelper.createLinear(mini ? 28 : 40, mini ? 28 : 40, Gravity.CENTER_VERTICAL | Gravity.RIGHT, 0, 0, mini ? 9 : 16, 0));", 1),
        ("            iconBackground.setDrawBorder(hasBackground && (resourcesProvider != null ? resourcesProvider.isDark() : Theme.isCurrentThemeDark()));\n",
         "            final boolean dark = resourcesProvider != null ? resourcesProvider.isDark() : Theme.isCurrentThemeDark();\n"
         "            final boolean tonal = !mini && hasBackground && org.telegram.messenger.TelegyouExpressive.design();\n"
         "            iconBackground.round = tonal;\n"
         "            iconBackground.setDrawBorder(hasBackground && !tonal && dark);\n"
         "            if (tonal) {\n"
         "                final int c = org.telegram.messenger.TelegyouExpressive.secondaryContainer(dark);\n"
         "                iconBackground.setColor(c, c);\n"
         "                iconView.setColorFilter(" + T + "onSecondaryContainer(dark), android.graphics.PorterDuff.Mode.SRC_IN);\n"
         "            } else {\n"
         "                iconView.clearColorFilter();\n"
         "            }\n"
         "            iconBackground.invalidateSelf();\n", 1),
        ("            private boolean border;\n", "            private boolean border;\n            boolean round;\n", 1),
        ("                final float r = dp(10);\n                AndroidUtilities.rectTmp.set(getBounds());\n",
         "                final float r = round ? getBounds().height() / 2f : dp(10);\n                AndroidUtilities.rectTmp.set(getBounds());\n", 1),
        ("            titleView.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16);\n            textLayout.addView(titleView",
         "            titleView.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16);\n"
         "            titleView.setTypeface(AndroidUtilities.bold());\n"
         "            textLayout.addView(titleView", 1),
        ("            subtitleView.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);\n            textLayout.addView(subtitleView",
         "            subtitleView.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);\n"
         "            subtitleView.setTypeface(org.telegram.messenger.TelegyouFont.regular());\n"
         "            textLayout.addView(subtitleView", 1),
        ("            super.onMeasure(\n"
         "                MeasureSpec.makeMeasureSpec(MeasureSpec.getSize(widthMeasureSpec), MeasureSpec.EXACTLY),\n"
         "                MeasureSpec.makeMeasureSpec(dp(mini ? 44 : twoLines ? 60 : 50), MeasureSpec.EXACTLY)\n"
         "            );\n",
         "            final int w = MeasureSpec.makeMeasureSpec(MeasureSpec.getSize(widthMeasureSpec), MeasureSpec.EXACTLY);\n"
         "            int h = dp(mini ? 44 : twoLines ? 68 : 58);\n"
         "            if (!mini) {\n"
         "                super.onMeasure(w, MeasureSpec.makeMeasureSpec(0, MeasureSpec.UNSPECIFIED));\n"
         "                h = Math.max(h, textLayout.getMeasuredHeight() + dp(24));\n"
         "            }\n"
         "            super.onMeasure(w, MeasureSpec.makeMeasureSpec(h, MeasureSpec.EXACTLY));\n", 1),
    ])
    p = ROOT / "ui/SettingsActivity.java"
    s = p.read_text(encoding="utf-8")
    s, n = re.subn(r'/\* Telegyou \*/ "Telegyou", org\.telegram\.messenger\.TelegyouLang\.t\("[^"]*"\)',
                   '"Telegyou Lite", "by zatsm1ka"', s)
    if n != 1:
        fail("строка Telegyou в настройках: %d" % n)
    p.write_text(s, encoding="utf-8")

    # --- Нижняя панель: подписи помещаются в пять вкладок
    edit("ui/MainTabsLayout.java", [
        ("maxTotalWidthForTabs < dp(330) ? 9f : 11f", "maxTotalWidthForTabs < dp(330) ? 9f : 10f", 1)])

    # --- Звонок: демонстрация экрана остаётся в нашем дизайне
    edit("ui/VoIPFragment.java", [
        ("        boolean video = state != null && (state.isCallingVideo() || currentUserIsVideo || callingUserIsVideo);\n",
         "        boolean sharing = service != null && service.isScreencast();\n"
         "        boolean video = state != null && (callingUserIsVideo || !sharing && (state.isCallingVideo() || currentUserIsVideo));\n", 1),
        ("(state != null && state.isConference())\n                || (service != null && service.isScreencast());",
         "(state != null && state.isConference());", 1),
        ("                    openSharePage = share;\n",
         "                    VoIPService sharingService = VoIPService.getSharedInstance();\n"
         "                    if (sharingService != null && sharingService.isScreencast() && currentUserIsVideo) {\n"
         "                        toggleCameraInput(); // stops the running screen share\n"
         "                        return;\n"
         "                    }\n"
         "                    openSharePage = share;\n", 1),
    ])
    edit("ui/TelegyouCallView.java", [
        ("night ? 0xffe8e1ee : 0xff3a3342", T + "onSurface(night)", 1),
        ("night ? 0xff2f283b : 0xfff2ecf6", T + "containerHigh(night)", 1),
        ("night ? 0xffd4c1ef : 0xff6d5a88", T + "primary(night)", 1),
        ("night ? 0xff2b1f3d : Color.WHITE", T + "onPrimary(night)", 1),
        ("night ? 0xff141118 : incoming ? 0xfffbf8fd : 0xfffaf7fc", T + "surface(night)", 1),
        ("night ? 0xff1f1b26 : 0xfff2ecf6", T + "container(night)", 1),
        ("night ? 0xff312a3d : 0xffe6dcee", T + "secondaryContainer(night)", 1),
        ("night ? 0xffd8c6f2 : 0xff725f8e", T + "primary(night)", 1),
        # значок и подпись по центру кнопки
        ("                b.setTextSize(10.5f);\n",
         "                b.setTextSize(android.util.TypedValue.COMPLEX_UNIT_DIP, 10.5f);\n"
         "                b.setIncludeFontPadding(false);\n"
         "                int free = dp((shortScreen ? 50 : 62) - 22 - 4) - b.getLineHeight();\n"
         "                b.setPadding(dp(2), Math.max(0, free / 2), dp(2), Math.max(0, free - free / 2));\n", 1),
        ("(Math.min(dp(480),getResources().getDisplayMetrics().widthPixels-dp(32))-dp(198))/2)",
         "(int) (Math.min(dp(480),getResources().getDisplayMetrics().widthPixels-dp(32))-dp(31)-v.getPaint().measureText(title))/2)", 1),
        ("        mark(speaker,s.isSpeakerphoneOn());\n",
         "        mark(speaker,s.isSpeakerphoneOn());\n"
         "        boolean sharing = s.isScreencast();\n"
         "        mark(share,sharing);\n"
         "        share.setText(sharing ? \"%s\" : share.getContentDescription());\n" % esc("Стоп"), 1),
    ])

    # --- Одна пурпурная иконка
    p = pathlib.Path("TMessagesProj/src/main/AndroidManifest.xml")
    s = p.read_text(encoding="utf-8")
    kept = []

    def alias(m):
        if 'android:name="org.telegram.messenger.DefaultIcon"' in m.group(0):
            kept.append(1)
            return m.group(0)
        if ".LaunchActivity" in m.group(0) and re.search(r'messenger\.\w+Icon"', m.group(0)):
            return ""
        return m.group(0)

    s = re.sub(r"[ \t]*<activity-alias\b.*?</activity-alias>[ \t]*\n", alias, s, flags=re.S)
    if len(kept) != 1:
        fail("DefaultIcon в манифесте: %d" % len(kept))
    if "tgy_ic_" in s:
        fail("в манифесте остались лишние иконки")
    p.write_text(s, encoding="utf-8")
    removed = 0
    for f in list(pathlib.Path("TMessagesProj/src/main/res").glob("*/tgy_ic_*")):
        f.unlink()
        removed += 1
    print("lite: удалено файлов иконок:", removed)
    edit("ui/ThemeActivity.java", [
        ("            appIconHeaderRow = rowCount++;\n            appIconSelectorRow = rowCount++;\n            appIconShadowRow = rowCount++;\n", "", 1)])
    p = ROOT / "ui/TelegyouLookFragment.java"
    s = p.read_text(encoding="utf-8")
    s = cut(s, '        list.addView(TelegyouUi.section(c, TelegyouLang.t("%s")));' % esc("Иконка приложения"),
            "        LinearLayout prev = new LinearLayout(c);", "иконка")
    s = s.replace('TelegyouUi.text(c, "Telegyou", 30', 'TelegyouUi.text(c, "Telegyou Lite", 30')
    p.write_text(s, encoding="utf-8")

    # --- Название и подпись
    edit("ui/DialogsActivity.java", [('new SpannableStringBuilder("Telegyou")', 'new SpannableStringBuilder("Telegyou Lite")', 1)])
    edit("ui/Stories/DialogStoriesCell.java", [('drawText("Telegyou"', 'drawText("Telegyou Lite"', 1)])
    edit("ui/IntroActivity.java", [('new SpannableStringBuilder("Telegyou")', 'new SpannableStringBuilder("Telegyou Lite")', 1)])

    # --- Мелочи для слабых телефонов: без бесконечной анимации фона и окна «Что нового» от Telegyou
    edit("ui/TelegyouUi.java", [
        ("                anim = ValueAnimator.ofFloat(0f, 1f);\n                anim.setDuration(26000);",
         "                if (%s) return;\n                anim = ValueAnimator.ofFloat(0f, 1f);\n                anim.setDuration(26000);" % LITE, 1)])
    edit("ui/TelegyouRelease.java", [("        return a != null && !a.isFinishing()", "        return !%s && a != null && !a.isFinishing()" % LITE, 1)])
    p = ROOT / "ui/TelegyouMotion.java"
    s = p.read_text(encoding="utf-8")
    old = "return TelegyouUi.round(tint(radius == 28 ? .17f : .055f), radius);"
    if s.count(old) != 1:
        fail("TelegyouMotion.panel")
    s = s.replace(old, "return TelegyouUi.round(" + T + "card(org.telegram.ui.ActionBar.Theme.isCurrentThemeDark()), radius);")
    p.write_text(s, encoding="utf-8")

    # --- Показ экрана: сбрасываем признак и при «Стоп», и при остановке из шторки Android
    edit("messenger/voip/VoIPService.java", [
        ("	public void stopScreenCapture() {\n",
         "	/** Ends a private call's screen share; does nothing when the camera is on instead. */\n"
         "	public void stopPrivateScreencast() {\n"
         "		if (groupCall != null || !isPrivateScreencast) return;\n"
         "		setVideoState(false, Instance.VIDEO_STATE_INACTIVE);\n"
         "		clearCamera();\n"
         "		isPrivateScreencast = false;\n"
         "		for (int a = 0; a < stateListeners.size(); a++) {\n"
         "			stateListeners.get(a).onVideoAvailableChange(isVideoAvailable());\n"
         "		}\n"
         "	}\n\n"
         "	public void stopScreenCapture() {\n"
         "		if (groupCall == null) {\n"
         "			stopPrivateScreencast();\n"
         "			return;\n"
         "		}\n", 1)])
    edit("ui/VoIPFragment.java", [
        ("                    if (sharingService != null && sharingService.isScreencast() && currentUserIsVideo) {\n"
         "                        toggleCameraInput(); // stops the running screen share\n",
         "                    if (sharingService != null && sharingService.isScreencast()) {\n"
         "                        sharingService.stopPrivateScreencast();\n"
         "                        previousState = currentState;\n"
         "                        updateViewState();\n", 1)])
    # Волна вокруг аватарки больше не обрезается по краям
    edit("ui/TelegyouCallView.java", [("float r=mid*(incoming?.64f:.6f)*", "float r=mid*(incoming?.64f:.5f)*", 1)])

    # --- Живое превью камеры в галерее (его выключал режим экономии)
    edit("ui/Components/ChatAttachAlertPhotoLayout.java", [
        ("!LiteMode.isEnabled(LiteMode.FLAGS_CHAT)", "(!%s && !LiteMode.isEnabled(LiteMode.FLAGS_CHAT))" % LITE, 3)])

    # --- Аватарки с волнистым краем
    C = "org.telegram.messenger.TelegyouCookie."
    p = ROOT / "messenger/ImageReceiver.java"
    s = p.read_text(encoding="utf-8")
    old = "    private final Path roundPath = new Path();\n"
    if s.count(old) != 1:
        fail("ImageReceiver.roundPath")
    s = s.replace(old, old + "    /** Telegyou Lite: draw full circles as a scalloped cookie. */\n    public boolean cookie;\n")
    old = "canvas.drawRoundRect(roundRect, roundRadius[0], roundRadius[0], roundPaint);"
    if s.count(old) != 2:
        fail("ImageReceiver.drawRoundRect: %d" % s.count(old))
    s = s.replace(old, "if (cookie && backgroundThreadDrawHolder == null && TelegyouCookie.fits(roundRect, roundRadius[0])) "
                       "canvas.drawPath(TelegyouCookie.set(roundPath, roundRect), roundPaint); else " + old)
    p.write_text(s, encoding="utf-8")
    edit("ui/Components/AvatarDrawable.java", [
        ("    private int roundRadius = -1;\n",
         "    private int roundRadius = -1;\n    public boolean cookie;\n    private android.graphics.Path cookiePath;\n", 1),
        ("            if (roundRadius > 0) {\n                AndroidUtilities.rectTmp.set(0, 0, size, size);\n",
         "            if (cookie && roundRadius <= 0) {\n"
         "                if (cookiePath == null) cookiePath = new android.graphics.Path();\n"
         "                AndroidUtilities.rectTmp.set(0, 0, size, size);\n"
         "                canvas.drawPath(" + C + "set(cookiePath, AndroidUtilities.rectTmp), backgroundPaint);\n"
         "            } else if (roundRadius > 0) {\n                AndroidUtilities.rectTmp.set(0, 0, size, size);\n", 1)])
    edit("ui/Components/VectorAvatarThumbDrawable.java", [
        ("            canvas.drawRoundRect(gradientTools.bounds, roundRadius, roundRadius, gradientTools.paint);\n",
         "            if (currentParent != null && currentParent.cookie && " + C + "fits(gradientTools.bounds, (int) roundRadius)) {\n"
         "                canvas.drawPath(" + C + "set(new android.graphics.Path(), gradientTools.bounds), gradientTools.paint);\n"
         "            } else canvas.drawRoundRect(gradientTools.bounds, roundRadius, roundRadius, gradientTools.paint);\n", 1)])
    edit("ui/Cells/DialogCell.java", [
        ("            avatarImage.setRoundRadius(avatarRadius);\n",
         "            avatarImage.setRoundRadius(avatarRadius);\n"
         "            avatarImage.cookie = avatarDrawable.cookie = avatarRadius == dp(28);\n", 1)])
    edit("ui/Cells/ProfileSearchCell.java", [
        ("        avatarDrawable = new AvatarDrawable();\n",
         "        avatarDrawable = new AvatarDrawable();\n        avatarImage.cookie = avatarDrawable.cookie = true;\n", 1)])
    edit("ui/Cells/UserCell.java", [
        ("        avatarImageView.setRoundRadius(dp(24));\n",
         "        avatarImageView.setRoundRadius(dp(24));\n"
         "        avatarImageView.getImageReceiver().cookie = avatarDrawable.cookie = true;\n", 1)])
    edit("ui/Components/ChatAvatarContainer.java", [
        ("        avatarImageView.setRoundRadius(dp(21));\n        addView(avatarImageView);\n",
         "        avatarImageView.setRoundRadius(dp(21));\n        addView(avatarImageView);\n"
         "        avatarImageView.getImageReceiver().cookie = avatarDrawable.cookie = true;\n", 1)])

    # --- Страницы мода: фон темнее карточек, иначе они сливаются
    edit("ui/TelegyouUi.java", [
        ("canvas.drawColor(org.telegram.messenger.TelegyouExpressive.surfaceContainerLow());",
         "canvas.drawColor(" + T + "page(org.telegram.ui.ActionBar.Theme.isCurrentThemeDark()));", 1)])
    p = ROOT / "ui/TelegyouPage.java"
    s = p.read_text(encoding="utf-8")
    s, n = re.subn(r"(public int getNavigationBarColor\(\) \{\n)",
                   r"\1        if (org.telegram.messenger.TelegyouExpressive.design()) return " + T
                   + "page(Theme.isCurrentThemeDark());\n", s)
    if n != 1:
        fail("TelegyouPage.getNavigationBarColor: %d" % n)
    p.write_text(s, encoding="utf-8")

    # --- Тематическая иконка Android 13+
    res = pathlib.Path("TMessagesProj/src/main/res")
    shutil.copy("lite/res/telegyou_main_mono.png", res / "mipmap-xxxhdpi/telegyou_main_mono.png")
    for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
        p = res / "mipmap-anydpi-v26" / name
        s = p.read_text(encoding="utf-8")
        if s.count("</adaptive-icon>") != 1 or "monochrome" in s:
            fail(name)
        p.write_text(s.replace("</adaptive-icon>",
                               '    <monochrome android:drawable="@mipmap/telegyou_main_mono"/>\n</adaptive-icon>'), encoding="utf-8")

    # --- Приватность: значки с чужого GitHub не загружаются и не показываются
    gate("messenger/BadgeManager.java", [
        ("refreshAsync(", ""), ("badgeOf(", "null"), ("decorate(", "name"), ("decorateChat(", "title")])
