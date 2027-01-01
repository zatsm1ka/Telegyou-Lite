#!/usr/bin/env python3
"""Telegyou Lite: облегчённый слой поверх Telegyou.

Запускается ПОСЛЕ telegyou-mod.sh и telegyou-ui.sh, из корня репозитория.
Если место для правки не найдено, скрипт останавливает сборку.
"""
import copy
import json
import pathlib
import re
import sys

sys.path.insert(0, "lite")
import design
import features
import material
import os
import v11
import v12

ROOT = pathlib.Path("TMessagesProj/src/main/java/org/telegram")
PKG = "com.telegyou.lite"
LITE = "org.telegram.messenger.TelegyouLite.ON"


def esc(s):
    return "".join(ch if ord(ch) < 128 else "\\u%04x" % ord(ch) for ch in s)


def note(s):
    return esc(s).replace("\n", "\\n")


def fail(msg):
    sys.exit("::error::lite: " + msg)


def edit(rel, pairs):
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    for old, new, count in pairs:
        found = s.count(old)
        if found != count:
            fail("%s: ожидалось %d, найдено %d: %s" % (rel, count, found, old[:90]))
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8")
    print("lite:", rel)


def gate(rel, methods):
    """Вставляет ранний выход первой строкой метода."""
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    for sig, ret in methods:
        rx = re.compile(r"(^    [^\n;=]*\bstatic [^\n;=]*\b" + re.escape(sig) + r"[^\n]*\{)[ \t]*\n", re.M)
        n = len(rx.findall(s))
        if n != 1:
            fail("%s: метод %s найден %d раз" % (rel, sig, n))
        line = "        if (%s) return%s;\n" % (LITE, " " + ret if ret else "")
        s = rx.sub(lambda m: m.group(1) + "\n" + line, s)
    p.write_text(s, encoding="utf-8")
    print("lite:", rel, "методов:", len(methods))


if (ROOT / "messenger/TelegyouLite.java").exists():
    print("lite: уже применено")
    sys.exit(0)

(ROOT / "messenger/TelegyouLite.java").write_text("""package org.telegram.messenger;

/** Telegyou Lite: compile-time switch, so R8 can drop the disabled code. */
public final class TelegyouLite {
    public static final boolean ON = true;
    private TelegyouLite() {}
}
""", encoding="utf-8")

# --- Слабое железо: класс LOW и все тяжёлые эффекты выключены по умолчанию
gate("messenger/SharedConfig.java", [("getDevicePerformanceClass(", "PERFORMANCE_CLASS_LOW")])
edit("messenger/LiteMode.java", [
    ("            defaultValue = PRESET_LOW;\n            batteryDefaultValue",
     "            defaultValue = TelegyouLite.ON ? 0 : PRESET_LOW;\n            batteryDefaultValue", 1)])

# --- Украшения
gate("ui/TelegyouSnow.java", [("isOn(", "false"), ("shedAllChats(", ""), ("shedChat(", "")])
gate("ui/TelegyouGarland.java", [("isOn(", "false"), ("title(", ""), ("strip(", ""), ("abovePanel(", "")])
edit("ui/LaunchActivity.java", [
    ("frameLayout.addView(org.telegram.ui.TelegyouGarland.customOverlay(this)",
     "if (!%s) frameLayout.addView(org.telegram.ui.TelegyouGarland.customOverlay(this)" % LITE, 1)])
gate("messenger/TelegyouStreak.java", [
    ("get(long dialogId)", "null"), ("decorateName(", "name"), ("pillActive(", "false"),
    ("record(", ""), ("tickAll(", "")])
gate("messenger/TelegyouQuests.java", [
    ("refreshAsync(", ""), ("count(", ""), ("countTotal(", ""), ("activeReward(", "null"), ("onAppOpen(", "")])

# --- Сторонние серверы: чужие баннеры и пересказ сообщений
gate("messenger/TelegyouBannerNet.java", [("preload(", ""), ("draw(", ""), ("load(", ""), ("loadVideo(", "")])
gate("messenger/TelegyouSummary.java", [("show(", "false"), ("open(", "")])

# --- Правила Telegram: без призрака, удалённых/изменённых и обхода Premium
gate("messenger/GhostMode.java", [
    ("get(String key)", "false"), ("shouldBlock(", "false"), ("isDeleted(", "false"),
    ("markDeleted(", ""), ("takeKeepMine(", "false")])
gate("messenger/TelegyouDeletedArchive.java", [
    ("void save(", ""), ("saveEdited(", ""), ("saveOn(", "false"), ("notifyOn(", "false")])
gate("messenger/EditHistory.java", [("record(", ""), ("has(", "false")])
gate("messenger/TelegyouPremiumShare.java", [("isPremium(", "false"), ("render(", "text")])
edit("ui/Stories/StoriesController.java", [
    ("final int countLimit = Integer.MAX_VALUE; // telegyou:freestories",
     "final int countLimit = UserConfig.getInstance(currentAccount).isPremium() ?\n"
     "            MessagesController.getInstance(currentAccount).config.storyExpiringLimitPremium.get() :\n"
     "            MessagesController.getInstance(currentAccount).config.storyExpiringLimitDefault.get();", 1)])
edit("ui/Components/AlertsCreator.java", [
    ("keepCellRef[0] = keepCell;",
     "keepCellRef[0] = keepCell;\n                if (%s) keepCell.setVisibility(android.view.View.GONE);" % LITE, 2),
    ('.getBoolean("keep_mine_last", false);', '.getBoolean("keep_mine_last", false) && !%s;' % LITE, 2)])

# Файл плагина открывается как обычный файл, без отсылки за другой сборкой в чужой канал
gate("messenger/TelegyouPluginOpen.java", [("boolean open(", "false")])

# --- Копии: ключи входа не уходят в облако, через adb backup и при переносе на другой телефон
p = pathlib.Path("TMessagesProj/src/main/AndroidManifest.xml")
s = p.read_text(encoding="utf-8")
for old, new in (('        android:allowBackup="true"\n',
                  '        android:allowBackup="false"\n'
                  '        android:dataExtractionRules="@xml/telegyou_lite_no_backup"\n'),
                 ('        android:restoreAnyVersion="true"\n', ""),
                 ('        android:backupAgent=".BackupAgent"\n', "")):
    if s.count(old) != 1:
        fail("манифест, копии: " + old.strip())
    s = s.replace(old, new)
p.write_text(s, encoding="utf-8")
domains = ("root", "file", "database", "sharedpref", "external", "device_root", "device_file", "device_database", "device_sharedpref")
rules = "".join('        <exclude domain="%s" path="."/>\n' % d for d in domains)
pathlib.Path("TMessagesProj/src/main/res/xml/telegyou_lite_no_backup.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n<data-extraction-rules>\n    <cloud-backup>\n%s    </cloud-backup>\n'
    '    <device-transfer>\n%s    </device-transfer>\n</data-extraction-rules>\n' % (rules, rules), encoding="utf-8")

# --- Пункты меню отключённых функций
edit("ui/ChatActivity.java", [
    ("headerItem.lazilyAddSubItem(0x7e38,", "if (!%s) headerItem.lazilyAddSubItem(0x7e38," % LITE, 1),
    ("telegyouArchNotifyItem = headerItem.lazilyAddSubItem(",
     "if (!%s) telegyouArchNotifyItem = headerItem.lazilyAddSubItem(" % LITE, 1)])
edit("ui/ProfileActivity.java", [
    ("if (myProfile) { // telegyou:questbtn", "if (myProfile && !%s) { // telegyou:questbtn" % LITE, 1),
    ("otherItem.addSubItem(0x7e1f,", "if (!%s) otherItem.addSubItem(0x7e1f," % LITE, 1)])
edit("ui/TelegyouDeepLink.java", [
    ("        BaseFragment dst;\n",
     '        if (%s && !java.util.Arrays.asList("appearance", "look", "language", "lang", "typing", "proxy").contains(page)) page = "";\n'
     "        BaseFragment dst;\n" % LITE, 1)])

# --- Соединение для уведомлений: остаётся, но без питомца и с редкой проверкой
edit("messenger/NotificationsService.java", [
    ("tickHandler.postDelayed(this, 45 * 1000L);", "tickHandler.postDelayed(this, 10 * 60 * 1000L);", 1),
    ("tickHandler.postDelayed(tick, 45 * 1000L);", "tickHandler.postDelayed(tick, 10 * 60 * 1000L);", 1),
    ("        String[] m = mood(this);\n        m[1] = TelegyouLang.t(m[1]);\n", "", 1),
    ('b.setContentTitle(m[0] + "  " + petName(this));', 'b.setContentTitle("Telegyou Lite");', 1),
    ("b.setContentText(m[1]);", 'b.setContentText("%s");' % esc("Соединение для уведомлений"), 1)])
p = ROOT / "messenger/NotificationsService.java"
s, n = re.subn(r"\n        b\.addAction\(0, [^\n]*ACT_(?:PET|FEED)[^\n]*", "", p.read_text(encoding="utf-8"))
if n != 2:
    fail("кнопки питомца: найдено %d" % n)
p.write_text(s, encoding="utf-8")

# --- Обычный экран настроек вместо WebView
rows = [
    ("Внешний вид", "Светлая и тёмная тема, цвета", "TelegyouLookFragment()"),
    ("Скорость и память", "Турбо, трафик, кэш, аватарки", "TelegyouLitePage(TelegyouLitePage.SPEED)"),
    ("Безопасность", "Уведомления, скриншоты", "TelegyouLitePage(TelegyouLitePage.PRIVACY)"),
    ("Нижняя панель", "Порядок и скрытие вкладок", "TelegyouLitePage(TelegyouLitePage.TABS)"),
    ("Защита от промахов", "Звонки, стикеры, голосовые", "TelegyouLitePage(TelegyouLitePage.CONFIRM)"),
    ("Кто печатает", "Подсказка, когда тебе пишут", "TelegyouTypingFragment()"),
    ("Прокси", "Настройки подключения", "TelegyouProxyFragment()"),
    ("Языки", "Язык интерфейса мода", "TelegyouLanguageFragment()"),
    ("Обновления и перенос", "Новые версии, настройки в файл", "TelegyouLitePage(TelegyouLitePage.TRANSFER)"),
]
body = "        card.addView(TelegyouUi.divider(c));\n".join(
    '        card.addView(TelegyouUi.arrowRow(c, TelegyouLang.t("%s"), TelegyouLang.t("%s"),\n'
    "                new TelegyouUi.OnClick() {\n"
    "                    @Override public void run() { presentFragment(new %s); }\n"
    "                }));\n" % (esc(a), esc(b), f) for a, b, f in rows)
(ROOT / "ui/TelegyouLiteFragment.java").write_text("""package org.telegram.ui;

import android.content.Context;
import android.widget.LinearLayout;

import org.telegram.messenger.TelegyouLang;

/** Telegyou Lite: native settings page, no WebView. */
public class TelegyouLiteFragment extends TelegyouPage {
    @Override
    protected String pageTitle() {
        return "Telegyou Lite";
    }

    @Override
    protected void build(final Context c, LinearLayout list) {
        LinearLayout card = TelegyouUi.card(c);
%s        list.addView(card);
        LinearLayout about = TelegyouUi.card(c);
        about.addView(TelegyouUi.arrowRow(c, TelegyouLang.t("@NEWS@"), org.telegram.messenger.BuildVars.BUILD_VERSION_STRING,
                () -> TelegyouLiteTools.showNews(getParentActivity())));
        about.addView(TelegyouUi.divider(c));
        about.addView(TelegyouUi.arrowRow(c, TelegyouLang.t("@BUG@"), TelegyouLang.t("@BUGSUB@"),
                () -> TelegyouLiteTools.reportBug(getParentActivity())));
        about.addView(TelegyouUi.divider(c));
        about.addView(TelegyouUi.arrowRow(c, TelegyouLang.t("@ORIG@"), "@telegyoumod",
                () -> org.telegram.messenger.browser.Browser.openUrl(getParentActivity(), TelegyouLiteTools.TELEGYOU)));
        TelegyouKit.add(list, about, 12);
        list.addView(TelegyouUi.note(c, "%s\\n\\n" + TelegyouLang.t(TelegyouLiteTools.official() ? "@OK@" : "@FAKE@")));
    }
}
""".replace("@OK@", esc("Подпись проверена: официальная сборка")).replace("@NEWS@", esc("Что нового")).replace("@BUG@", esc("Сообщить о баге")).replace("@BUGSUB@", esc("Модель телефона и версия, без переписки")).replace("@ORIG@", esc("Telegyou: оригинальный мод")).replace("@FAKE@", esc("Подпись чужая: это неофициальная сборка")) % (body, note("Версия %s, by zatsm1ka\n\nНеофициальный клиент. Основан на Telegyou от faermeng-design и daniilaivazyanwww-jpg и на Telegram для Android, GPL v2. Спасибо авторам Telegyou!" .replace("%s", pathlib.Path("lite/VERSION").read_text().strip(), 1))), encoding="utf-8")
edit("ui/SettingsActivity.java", [
    ("presentSettingFragment(new TelegyouWebFragment());", "presentSettingFragment(new TelegyouLiteFragment());", 1)])

# Внешний вид: убираем разделы снега/гирлянды и ссылку на экран эффектов
p = ROOT / "ui/TelegyouLookFragment.java"
s = p.read_text(encoding="utf-8")


def cut(s, start, end, what):
    a = s.find(start)
    b = s.find(end, a + 1)
    if a < 0 or b < 0:
        fail("TelegyouLookFragment: не найден раздел: " + what)
    return s[:a] + s[b:]


sec = '        list.addView(TelegyouUi.section(c, TelegyouLang.t("%s")));'
s = cut(s, sec % esc("Снег"), sec % esc("Время"), "снег и гирлянда")
a = s.find("        LinearLayout designCard = ")
a = s.rfind("        list.addView(TelegyouUi.section(", 0, a)
b = s.find("        list.addView(designCard);\n")
if a < 0 or b < a:
    fail("TelegyouLookFragment: не найден раздел дизайна")
s = s[:a] + s[b + len("        list.addView(designCard);\n"):]
p.write_text(s, encoding="utf-8")

design.run(ROOT, LITE, esc, fail, edit, gate, cut)
features.run(ROOT, LITE, esc, fail, edit, gate)
material.run(ROOT, LITE, fail, edit)
material.theme(ROOT, LITE, esc, fail, edit)
v11.run(ROOT, LITE, esc, fail, edit)
v12.run(ROOT, LITE, esc, fail, edit)

# --- Сборка: одна архитектура на файл, своё имя пакета (ставится рядом с Telegyou).
# Обычный файл для 32-битных телефонов (он ставится и на большинство 64-битных), отдельный для чисто 64-битных.
ABI = os.environ.get("LITE_ABI", "armeabi-v7a")
if ABI not in ("armeabi-v7a", "arm64-v8a"):
    fail("LITE_ABI: " + ABI)
p = pathlib.Path("TMessagesProj_App/build.gradle")
s = p.read_text(encoding="utf-8")
s, n = re.subn(r'(\n        afat \{\n            ndk \{\n                abiFilters )[^\n]*', r'\1"%s"' % ABI, s)
if n != 1:
    fail("abiFilters: найдено %d" % n)
p.write_text(s, encoding="utf-8")

# Нативный код библиотеки только под эту архитектуру: сборка заметно быстрее
p = pathlib.Path("TMessagesProj/build.gradle")
s = p.read_text(encoding="utf-8")
anchor = "    defaultConfig {\n        minSdk 23\n"
if s.count(anchor) != 1:
    fail("defaultConfig библиотеки не найден")
s = s.replace(anchor, anchor + '        ndk {\n            abiFilters "%s"\n        }\n' % ABI)
p.write_text(s, encoding="utf-8")

p = pathlib.Path("gradle.properties")
s, n = re.subn(r"(?m)^APP_PACKAGE=.*$", "APP_PACKAGE=" + PKG, p.read_text(encoding="utf-8"))
if n != 1:
    fail("APP_PACKAGE: найдено %d" % n)
p.write_text(s, encoding="utf-8")

for p in pathlib.Path(".").glob("TMessagesProj*/google-services.json"):
    data = json.loads(p.read_text(encoding="utf-8"))
    base = data["client"][0]
    for suffix in ("", ".beta", ".web"):
        c = copy.deepcopy(base)
        c["client_info"]["android_client_info"]["package_name"] = PKG + suffix
        data["client"].append(c)
    p.write_text(json.dumps(data, indent=2), encoding="utf-8")
p = pathlib.Path("TMessagesProj_AppHuawei/agconnect-services.json")
data = json.loads(p.read_text(encoding="utf-8"))
data["client"]["package_name"] = PKG
p.write_text(json.dumps(data, indent=2), encoding="utf-8")
print("lite: готово")
