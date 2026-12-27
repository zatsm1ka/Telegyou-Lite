package org.telegram.ui;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.view.View;
import android.widget.LinearLayout;

import org.telegram.messenger.BuildVars;
import org.telegram.messenger.NotificationCenter;
import org.telegram.messenger.TelegyouLang;
import org.telegram.messenger.TelegyouLitePrefs;
import org.telegram.messenger.Utilities;
import org.telegram.ui.ActionBar.AlertDialog;

import java.util.ArrayList;

/** Telegyou Lite: speed, privacy, tabs, confirmations and settings transfer. */
public class TelegyouLitePage extends TelegyouPage {
    public static final int SPEED = 0, PRIVACY = 1, TABS = 2, CONFIRM = 3, TRANSFER = 4;
    private static final String[] TITLES = {"Скорость и память", "Безопасность", "Нижняя панель", "Защита от промахов", "Обновления и перенос"};
    private static final String[] TAB_NAMES = {"Чаты", "Контакты", "Звонки", "Настройки", "Профиль"};
    private static final int[] LIMITS = {0, 300, 500, 1000, 2000, 5000};
    private static final int SAVE = 7301, OPEN = 7302;

    private final int kind;
    private LinearLayout card;

    public TelegyouLitePage(int kind) {
        this.kind = kind;
    }

    @Override
    protected String pageTitle() {
        return TelegyouLang.t(TITLES[kind]);
    }

    private void startCard(Context c, LinearLayout list) {
        card = TelegyouUi.card(c);
        TelegyouKit.add(list, card, list.getChildCount() > 1 ? 12 : 0);
    }

    private void row(Context c, View v) {
        if (card.getChildCount() > 0) card.addView(TelegyouUi.divider(c));
        card.addView(v);
    }

    private void toggle(Context c, String title, String sub, String key, boolean on, Runnable after) {
        row(c, new TelegyouUi.SwitchRow(c, TelegyouLang.t(title), sub == null ? null : TelegyouLang.t(sub), on, v -> {
            TelegyouLitePrefs.set(key, v);
            if (after != null) after.run();
        }));
    }

    private void arrow(Context c, String title, String value, Runnable run) {
        row(c, TelegyouUi.arrowRow(c, TelegyouLang.t(title), value, run::run));
    }

    private void redraw() {
        NotificationCenter.getGlobalInstance().postNotificationName(NotificationCenter.reloadInterface);
    }

    private void updatePrivacy() {
        if (getParentActivity() instanceof LaunchActivity) ((LaunchActivity) getParentActivity()).telegyouUpdatePrivacy(false);
    }

    private static String limit(int mb) {
        return mb == 0 ? TelegyouLang.t("Выкл.") : mb < 1000 ? mb + " МБ" : mb / 1000 + " ГБ";
    }

    private void choose(String title, String[] names, Utilities.Callback<Integer> pick) {
        CharSequence[] items = new CharSequence[names.length];
        for (int i = 0; i < names.length; i++) items[i] = TelegyouLang.t(names[i]);
        AlertDialog.Builder b = new AlertDialog.Builder(getParentActivity());
        b.setTitle(TelegyouLang.t(title));
        b.setItems(items, (dialog, which) -> {
            pick.run(which);
            rebuild();
        });
        showDialog(b.create());
    }

    @Override
    protected void build(final Context c, LinearLayout list) {
        startCard(c, list);
        if (kind == SPEED) {
            toggle(c, "Турбо", "Без анимаций и превью камеры, сами загружаются только фото", "turbo", TelegyouLitePrefs.turbo(), this::redraw);
            toggle(c, "Экономия трафика", "В мобильной сети: сжатые фото, видео и файлы по нажатию", "saver", TelegyouLitePrefs.saver(), null);
            arrow(c, "Лимит кэша", limit(TelegyouLitePrefs.cacheLimit()), () -> {
                String[] names = new String[LIMITS.length];
                for (int i = 0; i < names.length; i++) names[i] = limit(LIMITS[i]);
                choose("Лимит кэша", names, i -> TelegyouLitePrefs.setCacheLimit(LIMITS[i]));
            });
            String[] shapes = {"Волна", "Круг", "Квадрат"};
            arrow(c, "Форма аватарок", TelegyouLang.t(shapes[Math.max(0, Math.min(2, TelegyouLitePrefs.avatarShape()))]), () ->
                    choose("Форма аватарок", shapes, i -> {
                        TelegyouLitePrefs.set("avatar_shape", i);
                        redraw();
                    }));
            list.addView(TelegyouUi.note(c, TelegyouLang.t("Когда кэш больше лимита, сначала удаляются старые файлы. Из обычных чатов они загрузятся снова, а медиа секретных чатов восстановить нельзя.\n\nВ «Турбо» аватарки всегда круглые: так быстрее.")));
        } else if (kind == PRIVACY) {
            toggle(c, "Скрывать текст в уведомлениях", "Видно, от кого сообщение, но не что в нём", "hide_text", TelegyouLitePrefs.hideText(), null);
            toggle(c, "Запретить скриншоты", "И запись экрана внутри приложения", "no_screens", TelegyouLitePrefs.noScreens(), this::updatePrivacy);
            toggle(c, "Скрывать чаты в недавних", "Пустая карточка в списке приложений", "hide_recents", TelegyouLitePrefs.hideRecents(), this::updatePrivacy);
        } else if (kind == TABS) {
            ArrayList<Integer> order = TelegyouLitePrefs.tabOrder();
            for (int tab : order) {
                boolean hidden = TelegyouLitePrefs.isTabHidden(tab);
                arrow(c, TAB_NAMES[tab], hidden ? TelegyouLang.t("Скрыто") : null, () -> tabMenu(tab, hidden));
            }
            startCard(c, list);
            toggle(c, "Подписи под значками", null, "tab_labels", TelegyouLitePrefs.tabLabels(), null);
            startCard(c, list);
            arrow(c, "Применить", TelegyouLang.t("Перезапустить приложение"), () -> TelegyouLiteTools.askRestart(getParentActivity(), "Нижняя панель"));
            list.addView(TelegyouUi.note(c, TelegyouLang.t("Нажми на вкладку, чтобы передвинуть или скрыть её. «Чаты» и «Настройки» скрыть нельзя.")));
        } else if (kind == CONFIRM) {
            toggle(c, "Спрашивать перед звонком", null, "confirm_calls", TelegyouLitePrefs.confirmCalls(), null);
            toggle(c, "Спрашивать перед стикером", null, "confirm_stickers", TelegyouLitePrefs.confirmStickers(), null);
            toggle(c, "Прослушать голосовое перед отправкой", "Отпустил кнопку: запись ждёт, пока нажмёшь «Отправить»", "confirm_voice", TelegyouLitePrefs.confirmVoice(), null);
        } else {
            toggle(c, "Сообщать о новых версиях", "Проверка на GitHub раз в день", "updates", TelegyouLitePrefs.prefs().getBoolean("updates", true), null);
            arrow(c, "Проверить сейчас", BuildVars.BUILD_VERSION_STRING, () -> TelegyouLiteTools.checkUpdate(getParentActivity(), true));
            startCard(c, list);
            arrow(c, "Сохранить настройки", TelegyouLang.t("В файл, чтобы вернуть после прошивки"), () -> pick(Intent.ACTION_CREATE_DOCUMENT, SAVE));
            arrow(c, "Загрузить настройки", TelegyouLang.t("Из сохранённого файла"), () -> pick(Intent.ACTION_OPEN_DOCUMENT, OPEN));
            list.addView(TelegyouUi.note(c, TelegyouLang.t("В файле только оформление и переключатели мода. Аккаунта, переписки, прокси и своего шрифта там нет.")));
        }
    }

    private void tabMenu(int tab, boolean hidden) {
        String[] names = TelegyouLitePrefs.canHide(tab)
                ? new String[]{"Левее", "Правее", hidden ? "Показать" : "Скрыть"} : new String[]{"Левее", "Правее"};
        choose(TAB_NAMES[tab], names, i -> {
            if (i == 2) TelegyouLitePrefs.setTabHidden(tab, !hidden);
            else TelegyouLitePrefs.moveTab(tab, i == 0 ? -1 : 1);
        });
    }

    private void pick(String action, int code) {
        try {
            Intent i = new Intent(action);
            i.addCategory(Intent.CATEGORY_OPENABLE);
            i.setType(code == SAVE ? "application/json" : "*/*");
            if (code == SAVE) i.putExtra(Intent.EXTRA_TITLE, "telegyou-lite-settings.json");
            startActivityForResult(i, code);
        } catch (Throwable e) {
            TelegyouLiteTools.toast("На телефоне нет приложения «Файлы»");
        }
    }

    @Override
    public void onActivityResultFragment(int requestCode, int resultCode, Intent data) {
        if (resultCode != Activity.RESULT_OK || data == null || data.getData() == null) return;
        if (requestCode == SAVE) TelegyouLiteTools.save(data.getData());
        else if (requestCode == OPEN) TelegyouLiteTools.restore(getParentActivity(), data.getData());
    }
}
