"""Telegyou Lite 1.0: функции и безопасность. Вызывается из lite/apply.py."""
import pathlib
import re
import shutil


def run(ROOT, LITE, esc, fail, edit, gate):
    P = "org.telegram.messenger.TelegyouLitePrefs."
    TOOLS = "org.telegram.ui.TelegyouLiteTools."
    shutil.copy("lite/java/TelegyouLitePrefs.java", ROOT / "messenger/TelegyouLitePrefs.java")
    for name in ("TelegyouLiteTools.java", "TelegyouLitePage.java"):
        shutil.copy("lite/java/" + name, ROOT / "ui" / name)

    def rx(rel, pattern, repl, count):
        p = ROOT / rel
        s, n = re.subn(pattern, repl, p.read_text(encoding="utf-8"))
        if n != count:
            fail("%s: ожидалось %d, найдено %d: %s" % (rel, count, n, pattern[:80]))
        p.write_text(s, encoding="utf-8")
        print("lite:", rel)

    # --- Версия
    version = pathlib.Path("lite/VERSION").read_text().strip()
    p = pathlib.Path("gradle.properties")
    s, n = re.subn(r"(?m)^APP_VERSION_NAME=.*$", "APP_VERSION_NAME=" + version, p.read_text(encoding="utf-8"))
    if n != 1:
        fail("APP_VERSION_NAME")
    p.write_text(s, encoding="utf-8")
    p = pathlib.Path("TMessagesProj/src/main/assets/telegyou/index.html")
    p.write_text(p.read_text(encoding="utf-8").replace("3.9.2", version), encoding="utf-8")
    rx("ui/TelegyouRelease.java", r"3\.9\.2", version, 1)

    # --- Турбо
    edit("messenger/LiteMode.java", [
        ("        if (!ignorePowerSaving) {\n", "        if (!ignorePowerSaving && TelegyouLitePrefs.turbo()) return PRESET_POWER_SAVER;\n        if (!ignorePowerSaving) {\n", 1)])
    edit("ui/Components/ChatAttachAlertPhotoLayout.java", [
        ("(!%s && !LiteMode.isEnabled(LiteMode.FLAGS_CHAT))" % LITE, P + "turbo()", 3)])
    edit("ui/Components/AvatarDrawable.java", [
        ("if (cookie && roundRadius <= 0) {", "if (cookie && roundRadius <= 0 && org.telegram.messenger.TelegyouCookie.on()) {", 1)])

    # --- Трафик
    for name, cond, own in (("Mobile", "turbo() || TelegyouLitePrefs.saver()", "mobilePreset"),
                            ("WiFi", "turbo()", "wifiPreset"),
                            ("Roaming", "turbo() || TelegyouLitePrefs.saver()", "roamingPreset")):
        head = "    public Preset getCurrent%sPreset() {\n" % name
        edit("messenger/DownloadController.java", [
            (head, head + "        if (TelegyouLitePrefs.badNet()) return TelegyouLitePrefs.nothing();\n"
             "        if (TelegyouLitePrefs.%s) return TelegyouLitePrefs.photosOnly(%s.enabled);\n" % (cond, own), 1)])
    edit("messenger/AndroidUtilities.java", [
        ("    public static int getPhotoSize(boolean highQuality) {\n",
         "    public static int getPhotoSize(boolean highQuality) {\n        if (!highQuality && TelegyouLitePrefs.saverNow()) return 800;\n", 1)])

    # --- Лимит кэша
    edit("messenger/AutoDeleteMediaTask.java", [
        ("< 24 * 60 * 60) {\n            return;", "< TelegyouLitePrefs.cacheCheckSeconds()) {\n            return;", 1),
        ("            if (maxCacheGb != Integer.MAX_VALUE) {\n                long maxCacheSize;\n                if (maxCacheGb == 1) {",
         "            final int liteLimitMb = TelegyouLitePrefs.cacheLimit();\n"
         "            if (maxCacheGb != Integer.MAX_VALUE || liteLimitMb > 0) {\n                long maxCacheSize;\n"
         "                if (liteLimitMb > 0) {\n                    maxCacheSize = liteLimitMb * 1024L * 1024L;\n"
         "                } else if (maxCacheGb == 1) {", 1)])

    # --- Уведомления без текста. Настройки, которые уходят на сервер Telegram, не меняются
    p = ROOT / "messenger/NotificationsController.java"
    s = p.read_text(encoding="utf-8")
    out, n = [], 0
    for line in s.split("\n"):
        if "show_previews" not in line:
            line, k = re.subn(r'((?:preferences|getAccountInstance\(\)\.getNotificationsSettings\(\))\.getBoolean\("EnablePreview(?:All|Group|Channel)", true\))',
                              r"(\1 && !TelegyouLitePrefs.hideText())", line)
            n += k
        out.append(line)
    if n != 13:
        fail("NotificationsController: превью %d" % n)
    p.write_text("\n".join(out), encoding="utf-8")

    # --- Скриншоты и недавние приложения
    edit("ui/LaunchActivity.java", [
        ("    private FlagSecureReason flagSecureReason;\n",
         "    private FlagSecureReason flagSecureReason;\n"
         "    private FlagSecureReason telegyouRecentsReason;\n"
         "    private boolean telegyouPaused;\n\n"
         "    /** Telegyou Lite: screenshots and the recent apps card. */\n"
         "    public void telegyouUpdatePrivacy(boolean paused) {\n"
         "        telegyouPaused = paused;\n"
         "        if (flagSecureReason != null) flagSecureReason.invalidate();\n"
         "        if (Build.VERSION.SDK_INT >= 33) {\n"
         "            setRecentsScreenshotEnabled(!" + P + "hideRecents());\n"
         "        } else if (telegyouRecentsReason != null) {\n"
         "            telegyouRecentsReason.invalidate();\n"
         "        }\n"
         "    }\n", 1),
        ("() -> SharedConfig.passcodeHash.length() > 0 && !SharedConfig.allowScreenCapture);\n        flagSecureReason.attach();\n",
         "() -> SharedConfig.passcodeHash.length() > 0 && !SharedConfig.allowScreenCapture || " + P + "noScreens());\n"
         "        flagSecureReason.attach();\n"
         "        telegyouRecentsReason = new FlagSecureReason(getWindow(), () -> telegyouPaused && " + P + "hideRecents());\n"
         "        telegyouRecentsReason.attach();\n", 1),
        ("    protected void onPause() {\n        super.onPause();\n",
         "    protected void onPause() {\n        telegyouUpdatePrivacy(true);\n        super.onPause();\n", 1),
        ("        super.onResume();\n        WidgetMedia.onAppPaused(false);\n",
         "        super.onResume();\n        telegyouUpdatePrivacy(false);\n        " + TOOLS + "onResume(this);\n        WidgetMedia.onAppPaused(false);\n", 1),
        ("        if (flagSecureReason != null) {\n            flagSecureReason.detach();\n        }\n",
         "        if (flagSecureReason != null) {\n            flagSecureReason.detach();\n        }\n"
         "        if (telegyouRecentsReason != null) {\n            telegyouRecentsReason.detach();\n        }\n", 1)])
    edit("ui/PhotoViewer.java", [
        ("            if (chatActivity != null && chatActivity.getCurrentEncryptedChat() != null ||\n                avatarsDialogId != 0",
         "            if (" + P + "noScreens() || chatActivity != null && chatActivity.getCurrentEncryptedChat() != null ||\n                avatarsDialogId != 0", 1)])

    # --- Защита от промахов
    head = ("	public static void startCall(TLRPC.User user, boolean videoCall, boolean canVideoCall, final Activity activity, "
            "TLRPC.UserFull userFull, AccountInstance accountInstance) {\n")
    edit("ui/Components/voip/VoIPHelper.java", [
        (head, head + "		if (" + TOOLS + "holdCall(activity, videoCall, () -> startCall(user, videoCall, canVideoCall, activity, userFull, accountInstance))) return;\n", 1)])
    head = "    public void onStickerSelected(TLRPC.Document sticker, String query, Object parent, MessageObject.SendAnimationData sendAnimationData, boolean clearsInputField, boolean notify, int scheduleDate, int scheduleRepeatPeriod) {\n"
    edit("ui/Components/ChatActivityEnterView.java", [
        ("    private boolean telegyouSkipPremiumShare;\n",
         "    private boolean telegyouSkipPremiumShare;\n    private boolean telegyouStickerAllowed;\n", 1),
        (head, head +
         "        if (" + P + "confirmStickers() && !telegyouStickerAllowed && (!isInScheduleMode() || scheduleDate != 0)) {\n"
         "            " + TOOLS + "ask(parentActivity, \"Отправить стикер?\", null, \"Отправить\", () -> {\n"
         "                telegyouStickerAllowed = true;\n"
         "                try {\n"
         "                    onStickerSelected(sticker, query, parent, sendAnimationData, clearsInputField, notify, scheduleDate, scheduleRepeatPeriod);\n"
         "                } finally {\n"
         "                    telegyouStickerAllowed = false;\n"
         "                }\n"
         "            });\n"
         "            return;\n"
         "        }\n", 1),
        ("                                if (AlertsCreator.needsPaidMessageAlert(currentAccount, dialog_id)) {\n"
         "                                    if (sendButtonVisible) {\n",
         "                                if (" + P + "confirmVoice() && !isInScheduleMode() && !MediaController.getInstance().isRecordingPaused()\n"
         "                                        && !AlertsCreator.needsPaidMessageAlert(currentAccount, dialog_id)) {\n"
         "                                    // the same pause as before a paid message: the recording waits in the panel\n"
         "                                    if (sendButtonVisible) {\n"
         "                                        calledRecordRunnable = true;\n"
         "                                    }\n"
         "                                    MediaController.getInstance().toggleRecordingPause(voiceOnce);\n"
         "                                    delegate.needStartRecordAudio(0);\n"
         "                                    if (slideText != null) {\n"
         "                                        slideText.setEnabled(false);\n"
         "                                    }\n"
         "                                    return true;\n"
         "                                }\n"
         "                                if (AlertsCreator.needsPaidMessageAlert(currentAccount, dialog_id)) {\n"
         "                                    if (sendButtonVisible) {\n", 1)])

    # --- Нижняя панель
    tabs = []
    for i, name in enumerate(("CHATS", "NEWS_OR_CONTACTS", "CALLS", "SETTINGS", "PROFILE")):
        tabs.append(("private static final int POSITION_%s = %d;" % (name, i),
                     "private static final int POSITION_%s = %stabPosition(%d);" % (name, P, i), 1))
    edit("ui/MainTabsActivity.java", tabs + [
        ("new boolean[TABS_COUNT];", "new boolean[16];", 1),
        ("        return TABS_COUNT;\n", "        return " + P + "tabCount();\n", 1),
        ("        for (int index = 0; index < tabs.length; index++) {\n            final GlassTabView view = tabs[index];\n",
         "        for (final int index : " + P + "tabViewOrder()) {\n            final GlassTabView view = tabs[index];\n", 1),
        ("tabs[INDEX_NEWS], newsTabShown, animated);", "tabs[INDEX_NEWS], newsTabShown && %stabShown(1), animated);" % P, 1),
        ("tabs[INDEX_CONTACTS], !newsTabShown, animated);", "tabs[INDEX_CONTACTS], !newsTabShown && %stabShown(1), animated);" % P, 1),
        ("tabs[INDEX_CALLS], true, animated);",
         "tabs[INDEX_CALLS], %stabShown(2), animated);\n            tabsView.setViewVisible(tabs[INDEX_PROFILE], %stabShown(4), animated);" % (P, P), 1)])
    edit("ui/Components/glass/GlassTabView.java", [
        ("            if (backupImageView != null) backupImageView.setTranslationY(dp(7) - dp(1) * f);\n",
         "            if (backupImageView != null) backupImageView.setTranslationY(dp(7) - dp(1) * f);\n"
         "            if (!" + P + "tabLabels()) {\n"
         "                textView.setVisibility(GONE);\n"
         "                setContentDescription(textView.getText());\n"
         "                imageView.setTranslationY(dp(12));\n"
         "                if (backupImageView != null) backupImageView.setTranslationY(dp(12));\n"
         "            }\n", 1)])

    # --- Прокси: отступы, как на остальных страницах, и предупреждение на виду
    ON = "org.telegram.messenger.TelegyouExpressive.onM3Accent(org.telegram.ui.ActionBar.Theme.isCurrentThemeDark())"
    edit("ui/TelegyouProxyFragment.java", [
        ("        LinearLayout.LayoutParams p = TelegyouUi.matchWrap();\n        p.topMargin = TelegyouUi.dp(topDp);\n        list.addView(v, p);\n",
         "        LinearLayout.LayoutParams p = TelegyouUi.matchWrap();\n"
         "        android.view.ViewGroup.LayoutParams own = v.getLayoutParams();\n"
         "        boolean margins = own instanceof LinearLayout.LayoutParams && ((LinearLayout.LayoutParams) own).leftMargin > 0;\n"
         "        p.leftMargin = p.rightMargin = margins ? ((LinearLayout.LayoutParams) own).leftMargin : TelegyouUi.dp(16);\n"
         "        p.topMargin = TelegyouUi.dp(topDp);\n        list.addView(v, p);\n", 1),
        ("        }), 14); // telegyou:freeproxy\n",
         "        }), 14); // telegyou:freeproxy\n"
         "        add(list, TelegyouUi.note(c, org.telegram.messenger.TelegyouLang.t(\"%s\")), 10);\n"
         % esc("Осторожно: бесплатные серверы держат незнакомые люди. Переписку они не прочитают, но увидят твой IP-адрес."), 1)])
    edit("ui/TelegyouUi.java", [
        ("withAlpha(TelegyouTheme.accent(), 255), true);",
         "org.telegram.messenger.TelegyouExpressive.m3Accent(org.telegram.ui.ActionBar.Theme.isCurrentThemeDark()), true);", 1)])
    # Текст на акцентных кнопках: цвет в пару к светлому акценту
    for name in ("Proxy", "Look", "Design"):
        p = ROOT / ("ui/Telegyou%sFragment.java" % name)
        s = p.read_text(encoding="utf-8")
        if "TelegyouTheme.onAccent()" not in s:
            fail("onAccent: " + name)
        p.write_text(re.sub(r"(?:org\.telegram\.messenger\.)?TelegyouTheme\.onAccent\(\)", ON, s), encoding="utf-8")
    p = ROOT / "ui/TelegyouKit.java"
    p.write_text(re.sub(r"TelegyouTheme\.onAccent\(\)", ON, p.read_text(encoding="utf-8")), encoding="utf-8")
