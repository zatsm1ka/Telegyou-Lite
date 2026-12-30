package org.telegram.ui;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.widget.LinearLayout;
import android.widget.TextView;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.BuildVars;
import org.telegram.messenger.NotificationCenter;
import org.telegram.messenger.TelegyouLang;
import org.telegram.messenger.TelegyouLitePrefs;
import org.telegram.messenger.TelegyouTones;
import org.telegram.messenger.Utilities;
import org.telegram.ui.ActionBar.AlertDialog;
import org.telegram.ui.ActionBar.Theme;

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
            toggle(c, "Турбо", "Без анимаций и превью камеры, сами загружаются только фото", "turbo", TelegyouLitePrefs.turboSetting(), this::redraw);
            toggle(c, "Турбо при экономии заряда", "Включается само, когда на телефоне режим энергосбережения", "auto_turbo", TelegyouLitePrefs.autoTurbo(), this::redraw);
            toggle(c, "Экономия трафика", "В мобильной сети: сжатые фото, видео и файлы по нажатию", "saver", TelegyouLitePrefs.saver(), null);
            toggle(c, "Плохой интернет", "Везде: фото, видео и файлы только по нажатию, фото уходят сжатыми", "bad_net", TelegyouLitePrefs.badNet(), null);
            arrow(c, "Лимит кэша", limit(TelegyouLitePrefs.cacheLimit()), () -> {
                String[] names = new String[LIMITS.length];
                for (int i = 0; i < names.length; i++) names[i] = limit(LIMITS[i]);
                choose("Лимит кэша", names, i -> TelegyouLitePrefs.setCacheLimit(LIMITS[i]));
            });
            String[] keep = {"Как в Telegram", "Старше недели", "Старше месяца"};
            arrow(c, "Удалять старые медиа", TelegyouLang.t(keep[Math.max(0, Math.min(2, TelegyouLitePrefs.keepMedia()))]), () ->
                    choose("Удалять старые медиа", keep, TelegyouLitePrefs::setKeepMedia));
            String[] shapes = {"Волна", "Круг", "Квадрат"};
            arrow(c, "Форма аватарок", TelegyouLang.t(shapes[Math.max(0, Math.min(2, TelegyouLitePrefs.avatarShape()))]), () ->
                    choose("Форма аватарок", shapes, i -> {
                        TelegyouLitePrefs.set("avatar_shape", i);
                        redraw();
                    }));
            list.addView(TelegyouUi.note(c, TelegyouLang.t("Когда кэш больше лимита, сначала удаляются старые файлы. Из обычных чатов они загрузятся снова, а медиа секретных чатов восстановить нельзя.\n\nСтарые медиа удаляются сами раз в день: из обычных чатов их можно загрузить снова.\n\nВ «Турбо» аватарки всегда круглые: так быстрее.")));
        } else if (kind == PRIVACY) {
            toggle(c, "Скрывать текст в уведомлениях", "Видно, от кого сообщение, но не что в нём", "hide_text", TelegyouLitePrefs.hideText(), null);
            toggle(c, "Запретить скриншоты", "И запись экрана внутри приложения", "no_screens", TelegyouLitePrefs.noScreens(), this::updatePrivacy);
            toggle(c, "Скрывать чаты в недавних", "Пустая карточка в списке приложений", "hide_recents", TelegyouLitePrefs.hideRecents(), this::updatePrivacy);
        } else if (kind == TABS) {
            ArrayList<Integer> order = TelegyouLitePrefs.tabOrder();
            LinearLayout rows = new LinearLayout(c);
            rows.setOrientation(LinearLayout.VERTICAL);
            for (int tab : order) rows.addView(tabRow(c, rows, tab));
            card.addView(rows);
            startCard(c, list);
            toggle(c, "Подписи под значками", null, "tab_labels", TelegyouLitePrefs.tabLabels(), null);
            startCard(c, list);
            arrow(c, "Применить", TelegyouLang.t("Перезапустить приложение"), () -> TelegyouLiteTools.askRestart(getParentActivity(), "Нижняя панель"));
            list.addView(TelegyouUi.note(c, TelegyouLang.t("Потяни за полоски слева, чтобы передвинуть вкладку. Переключатель справа скрывает её. «Чаты» и «Настройки» скрыть нельзя.")));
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

    /** Drag handle, name and a switch. A tap on the row still offers the move without dragging. */
    private View tabRow(Context c, LinearLayout rows, int tab) {
        final boolean dark = Theme.isCurrentThemeDark();
        LinearLayout row = new LinearLayout(c);
        row.setTag(tab);
        row.setGravity(Gravity.CENTER_VERTICAL);
        row.setMinimumHeight(AndroidUtilities.dp(60));
        row.setPadding(AndroidUtilities.dp(4), 0, AndroidUtilities.dp(18), 0);

        View handle = new View(c) {
            private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);

            @Override
            protected void onDraw(Canvas canvas) {
                paint.setColor(TelegyouTones.onSurfaceVariant(dark));
                float x = getWidth() / 2f, y = getHeight() / 2f, w = AndroidUtilities.dp(9), h = AndroidUtilities.dp(1);
                for (int i = -1; i <= 1; i++) {
                    float cy = y + i * AndroidUtilities.dp(5);
                    canvas.drawRoundRect(x - w, cy - h, x + w, cy + h, h, h, paint);
                }
            }
        };
        handle.setContentDescription(TelegyouLang.t("Передвинуть"));
        handle.setOnTouchListener(new View.OnTouchListener() {
            private float from;

            @Override
            public boolean onTouch(View v, MotionEvent e) {
                int action = e.getActionMasked();
                if (action == MotionEvent.ACTION_DOWN) {
                    from = e.getRawY();
                    row.animate().cancel();
                    row.setTranslationY(0);
                    row.setTranslationZ(AndroidUtilities.dp(1));
                    row.setBackground(TelegyouUi.round(TelegyouTones.containerHighest(dark), 20));
                    v.getParent().requestDisallowInterceptTouchEvent(true);
                } else if (action == MotionEvent.ACTION_MOVE) {
                    float y = e.getRawY() - from;
                    int at = rows.indexOfChild(row), step = y > 0 ? 1 : -1;
                    View near = rows.getChildAt(at + step);
                    // The neighbour is moved, not this row: a removed view would lose the touch.
                    if (near != null && Math.abs(y) > near.getHeight() / 2f) {
                        rows.removeView(near);
                        rows.addView(near, at);
                        from += step * near.getHeight();
                        y = e.getRawY() - from;
                    }
                    if (near == null) y = 0;
                    row.setTranslationY(y);
                } else if (action == MotionEvent.ACTION_UP || action == MotionEvent.ACTION_CANCEL) {
                    row.animate().translationY(0).setDuration(120).start();
                    row.setTranslationZ(0);
                    row.setBackground(null);
                    ArrayList<Integer> order = new ArrayList<>();
                    for (int i = 0; i < rows.getChildCount(); i++) order.add((Integer) rows.getChildAt(i).getTag());
                    TelegyouLitePrefs.setTabOrder(order);
                }
                return true;
            }
        });
        row.addView(handle, new LinearLayout.LayoutParams(AndroidUtilities.dp(52), AndroidUtilities.dp(60)));

        TextView name = TelegyouUi.text(c, TelegyouLang.t(TAB_NAMES[tab]), 17, 0xFFFFFFFF, true);
        row.addView(name, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        if (TelegyouLitePrefs.canHide(tab)) {
            boolean shown = !TelegyouLitePrefs.isTabHidden(tab);
            name.setAlpha(shown ? 1f : .5f);
            TelegyouUi.Sw sw = new TelegyouUi.Sw(c, shown);
            sw.setContentDescription(TelegyouLang.t("Показывать") + ": " + TelegyouLang.t(TAB_NAMES[tab]));
            sw.setOnClickListener(v -> {
                boolean now = !sw.isChecked();
                sw.setChecked(now, true);
                name.setAlpha(now ? 1f : .5f);
                TelegyouLitePrefs.setTabHidden(tab, !now);
            });
            row.addView(sw);
        }
        row.setOnClickListener(v -> choose(TAB_NAMES[tab], new String[]{"Левее", "Правее"},
                i -> TelegyouLitePrefs.moveTab(tab, i == 0 ? -1 : 1)));
        return row;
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
