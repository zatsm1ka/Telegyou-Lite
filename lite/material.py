"""Telegyou Lite: Material You вместо «стекла» и прозрачных карточек. Вызывается из lite/apply.py."""
import re


def run(ROOT, LITE, fail, edit):
    M = "org.telegram.messenger."
    DESIGN = LITE + " && " + M + "TelegyouExpressive.design()"
    BLUR = "ui/Components/blur3/drawable/"

    # --- «Стекло»: сплошной тон без бликов и обводок. Заодно не нужен захват фона для размытия.
    edit(BLUR + "color/BlurredBackgroundProviderBuilder.java", [
        ("    private ColorProvider shadowColor;\n",
         "    // telegyou-lite: 1 is a bar or a round button, 2 is a menu or a sheet with its own color and shadow\n"
         "    private int solid;\n\n"
         "    public BlurredBackgroundProviderBuilder solid(int kind) {\n"
         "        solid = %s ? kind : 0;\n"
         "        return this;\n"
         "    }\n\n"
         "    private boolean isSolid(int kind) {\n"
         "        return solid == kind && %sTelegyouExpressive.design();\n"
         "    }\n\n"
         "    private ColorProvider shadowColor;\n" % (LITE, M), 1),
        ("        return get(shadowColor, 0);", "        return isSolid(1) ? 0 : get(shadowColor, 0);", 1),
        ("        return get(backgroundColor, 0);",
         "        if (isSolid(1)) return %sTelegyouTones.containerHighest(isDark());\n"
         "        return isSolid(2) ? get(backgroundColor, 0) | 0xFF000000 : get(backgroundColor, 0);" % M, 1)])

    p = ROOT / (BLUR + "color/impl/BlurredBackgroundProviderImpl.java")
    s = p.read_text(encoding="utf-8")
    for kind, names in [
        (1, ["mainTabs", "topPanel", "topPanelTabs", "tabsPanelNoShadow", "emojiViewButton", "attachMenuSearch",
             "simpleActionBar", "inputFieldShareAlert"]),
        (2, ["messageMenuBackground", "scrimMenuBackground", "frostedSheet", "topPanelChatActivityTags",
             "topPanelChatActivitySearchListBg", "bulletin", "premiumButton"])]:
        for name in names:
            rx = re.compile(r"(BlurredBackgroundProvider " + name + r"\(Theme\.ResourcesProvider resourcesProvider\) \{\n"
                            r"(?:        //[^\n]*\n)?        return new BlurredBackgroundProviderBuilder\(resourcesProvider\))\n")
            s, n = rx.subn(lambda m: m.group(1) + "\n            .solid(%d)\n" % kind, s)
            if n != 1:
                fail("стекло: %s найден %d раз" % (name, n))
    old = "Theme.isCompactMode(resourcesProvider) ? Theme.getColor(Theme.key_chat_compact_glassShadow"
    if s.count(old) != 1:
        fail("стекло: тень компактного режима")
    s = s.replace(old, "!%s && %s" % (LITE, old))
    p.write_text(s, encoding="utf-8")

    edit(BLUR + "color/BlurredBackgroundColorProviderThemed.java", [
        ("            shadowColor = 0x20000000; //0x19000000;\n        }\n",
         "            shadowColor = 0x20000000; //0x19000000;\n        }\n"
         "        if (%s && alpha > .5f) {\n"
         "            backgroundColor = backgroundColorId == Theme.key_windowBackgroundWhite\n"
         "                    ? %sTelegyouTones.containerHighest(isDark()) : color | 0xFF000000;\n"
         "            strokeColorTop = strokeColorBottom = shadowColor = 0;\n"
         "        }\n" % (DESIGN, M), 1),
        ("        return compactOutlineKey >= 0 && ", "        return !%s && compactOutlineKey >= 0 && " % LITE, 1)])
    # Общее правило: у непрозрачной подложки нет ни блика, ни обводки
    edit(BLUR + "BlurredBackgroundDrawable.java", [
        ("        outlineWidth = colorProvider.getOutlineWidth();\n        if (colorProvider instanceof BlurredBackgroundProvider) {",
         "        outlineWidth = colorProvider.getOutlineWidth();\n"
         "        if (%s && (backgroundColor >>> 24) == 0xFF) {\n"
         "            strokeColorTop = strokeColorBottom = outlineShadowColor = outlineColor = 0;\n"
         "        }\n"
         "        if (colorProvider instanceof BlurredBackgroundProvider) {" % DESIGN, 1)])
    edit("ui/ChatActivity.java", [
        ("ColorUtils.setAlphaComponent(super.getBackgroundColor(), 216)",
         "ColorUtils.setAlphaComponent(super.getBackgroundColor(), %s ? 255 : 216)" % LITE, 2)])
    edit("ui/Components/FragmentFloatingButton.java", [
        ("return isDark() ? 0x04FFFFFF : 0x20000000;", "return %s ? 0 : isDark() ? 0x04FFFFFF : 0x20000000;" % LITE, 1)])

    # --- Карточки списков: профиль, контакты, группы. Раньше совпадали с фоном страницы.
    edit("ui/Components/RecyclerListView.java", [
        ("return %sTelegyouExpressive.surfaceContainerLow(); // telegyou:sectionTone" % M,
         "return %sTelegyouTones.listCard(resourcesProvider, 0); // telegyou:sectionTone" % M, 1),
        ("multAlpha(Theme.getColor(Theme.key_windowBackgroundWhite, resourcesProvider), alpha)",
         "multAlpha(%sTelegyouTones.listCard(resourcesProvider, Theme.getColor(Theme.key_windowBackgroundWhite, resourcesProvider)), alpha)" % M, 1),
        ("Theme.createRoundRectDrawable(0, Theme.getColor(Theme.key_windowBackgroundWhite, resourcesProvider))",
         "Theme.createRoundRectDrawable(0, %sTelegyouTones.listCard(resourcesProvider, Theme.getColor(Theme.key_windowBackgroundWhite, resourcesProvider)))" % M, 1),
        ("ColorUtils.setAlphaComponent(Theme.getColor(Theme.key_windowBackgroundWhite, resourcesProvider), paint.getAlpha())",
         "ColorUtils.setAlphaComponent(%sTelegyouTones.listCard(resourcesProvider, Theme.getColor(Theme.key_windowBackgroundWhite, resourcesProvider)), paint.getAlpha())" % M, 1)])

    # --- Кнопки в шапке профиля. Свой цвет профиля пользователя не трогаем.
    p = ROOT / "ui/ProfileActivity.java"
    s = p.read_text(encoding="utf-8")
    start = s.find("                actionBarBackgroundColor = currentColor;\n                hasColorById = false;\n")
    end = s.find("            if (!animated) {\n", start)
    if start < 0 or end < 0 or end - start > 2500 or s[start:end].count("btnColor = ") != 3:
        fail("профиль: цвет кнопок шапки")
    s = (s[:end] + "            if (%s && !hasColorById) {\n"
         "                btnColor = %sTelegyouTones.secondaryContainer(resourcesProvider != null ? resourcesProvider.isDark() : Theme.isCurrentThemeDark());\n"
         "            }\n" % (DESIGN, M) + s[end:])
    p.write_text(s, encoding="utf-8")

    # --- Значки строк (контакты, данные, хранилище): круглые тональные, как в настройках
    edit("ui/Cells/TextCell.java", [
        ("        final boolean border = resourcesProvider != null ? resourcesProvider.isDark() : Theme.isCurrentThemeDark();\n",
         "        final boolean border = resourcesProvider != null ? resourcesProvider.isDark() : Theme.isCurrentThemeDark();\n"
         "        if (%s) {\n"
         "            imageView.setColorFilter(new PorterDuffColorFilter(%sTelegyouTones.onSecondaryContainer(border), PorterDuff.Mode.SRC_IN));\n"
         "            imageView.setBackground(Theme.createRoundRectDrawable(dp(14), %sTelegyouTones.secondaryContainer(border)));\n"
         "            return;\n"
         "        }\n" % (DESIGN, M, M), 1)])

    # --- Архив: такая же карточка, как у чатов
    edit("ui/Cells/DialogCell.java", [
        ("return !isTopic && !isForumCell() && !isFolderCell() && !isDialogFolder() && currentDialogId != 0;",
         "return !isTopic && !isForumCell() && (%s && isDialogFolder() || !isFolderCell() && !isDialogFolder() && currentDialogId != 0);" % LITE, 1)])

    # --- Чат: плашки дат, «Канал создан», кнопки под постами больше не полупрозрачные
    edit("messenger/TelegyouExpressive.java", [
        ("        if (key == Theme.key_chat_serviceBackground || key == Theme.key_chat_serviceBackgroundSelected) {\n",
         "        if (key == Theme.key_chat_serviceBackground || key == Theme.key_chat_serviceBackgroundSelected) {\n"
         "            if (tones(isDark)) return key == Theme.key_chat_serviceBackground\n"
         "                    ? TelegyouTones.containerHigh(isDark) : TelegyouTones.containerHighest(isDark);\n", 1)])
