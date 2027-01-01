"""Telegyou Lite 1.2: медленный режим, кружки, Material You в чате, меньше лишней работы. Вызывается из lite/apply.py."""
import shutil

M = "org.telegram.messenger."
DESIGN = M + "TelegyouLite.ON && " + M + "TelegyouExpressive.design()"


def run(ROOT, LITE, esc, fail, edit):
    for name in ("TelegyouSlowMode", "TelegyouWave", "TelegyouChatTones"):
        shutil.copy("lite/java/%s.java" % name, ROOT / "messenger" / (name + ".java"))
    slow_mode(ROOT, LITE, fail, edit)
    round_video(edit)
    panels(edit)
    speed(edit)


def slow_mode(ROOT, LITE, fail, edit):
    enter = "ui/Components/ChatActivityEnterView.java"
    p = ROOT / enter
    s = p.read_text(encoding="utf-8")
    # Пока сообщение «отправлялось», поле оставалось закрытым, а всё поле ввода пересчитывалось 10 раз в секунду
    start = s.find("    private void updateSlowModeText() {\n")
    end = s.find("    public void addTopView(View view, int height) {\n", start)
    if start < 0 or end < 0 or end - start > 3000:
        fail("updateSlowModeText не найден")
    s = s[:start] + """    /** Telegyou Lite: the state lives in TelegyouSlowMode, a stuck message no longer locks the input. */
    private final org.telegram.messenger.TelegyouSlowMode telegyouSlowMode = new org.telegram.messenger.TelegyouSlowMode();
    private void updateSlowModeText() {
        AndroidUtilities.cancelRunOnUIThread(updateSlowModeRunnable);
        updateSlowModeRunnable = null;
        final int serverTime = ConnectionsManager.getInstance(currentAccount).getCurrentTime();
        if (info != null) {
            final SendMessagesHelper helper = SendMessagesHelper.getInstance(currentAccount);
            final boolean free = info.slowmode_seconds == 0 || ChatObject.isIgnoredChatRestrictionsForBoosters(info)
                    || ChatObject.hasAdminRights(accountInstance.getMessagesController().getChat(info.id));
            slowModeTimer = telegyouSlowMode.next(free, info.slowmode_seconds, info.slowmode_next_send_date, slowModeTimer, serverTime,
                    helper.isUploadingMessageIdDialog(dialog_id), helper.isSendingMessageIdDialog(dialog_id), SystemClock.elapsedRealtime());
            if (telegyouSlowMode.refresh) {
                accountInstance.getMessagesController().loadFullChat(info.id, 0, true);
            }
        } else {
            slowModeTimer = telegyouSlowMode.next(false, 0, 0, slowModeTimer, serverTime, false, false, 0);
        }
        if (slowModeTimer != 0) {
            slowModeButton.setText(AndroidUtilities.formatDurationNoHours(Math.max(1, telegyouSlowMode.left), false));
            if (delegate != null) {
                delegate.onUpdateSlowModeButton(slowModeButton, false, slowModeButton.getText());
            }
            AndroidUtilities.runOnUIThread(updateSlowModeRunnable = this::updateSlowModeText,
                    org.telegram.messenger.TelegyouSlowMode.delay(slowModeTimer, System.currentTimeMillis()));
        }
        if (!isInScheduleMode()) {
            checkSendButton(true);
        }
    }

""" + s[end:]
    p.write_text(s, encoding="utf-8")

    T = M + "TelegyouTones."
    edit(enter, [
        # После буста таймер оставался от прежнего состояния
        ("        if (ChatObject.isIgnoredChatRestrictionsForBoosters(chatInfo)) {\n            return;\n        }\n"
         "        setSlowModeTimer(chatInfo.slowmode_next_send_date);\n",
         "        if (ChatObject.isIgnoredChatRestrictionsForBoosters(chatInfo)) {\n            setSlowModeTimer(0);\n            return;\n        }\n"
         "        setSlowModeTimer(chatInfo.slowmode_next_send_date);\n", 1),
        # Таймер: тональная плашка вместо голых цифр и фиолетового градиента
        ("        public void setText(CharSequence text) {\n            textView.setText(text);\n            invalidate();\n        }\n\n"
         "        public void setPremiumMode(",
         "        public void setText(CharSequence text) {\n"
         "            if (%s) {\n"
         "                final boolean dark = Theme.isCurrentThemeDark();\n"
         "                textView.setTextColor(isPremiumMode ? %sonPrimaryContainer(dark) : %sonSecondaryContainer(dark));\n"
         "                textView.setTypeface(AndroidUtilities.bold());\n"
         "            }\n"
         "            textView.setText(text);\n            invalidate();\n        }\n\n"
         "        public void setPremiumMode(" % (DESIGN, T, T), 1),
        ("        protected void onDraw(Canvas canvas) {\n            if (isPremiumMode) {\n                canvas.save();\n                int heightRect = dp(26);\n",
         "        protected void onDraw(Canvas canvas) {\n"
         "            if (%s) {\n"
         "                final boolean dark = Theme.isCurrentThemeDark();\n"
         "                final float right = getMeasuredWidth() - getPaddingRight(), cy = getMeasuredHeight() / 2f;\n"
         "                final float icon = isPremiumMode ? closeDrawable.getIntrinsicWidth() : 0;\n"
         "                final float left = right - textView.getTextWidth() - icon;\n"
         "                bgRect.set(Math.max(0, left - dp(10)), cy - dp(15), right + dp(10), cy + dp(15));\n"
         "                telegyouPill.setColor(isPremiumMode ? %sprimaryContainer(dark) : %ssecondaryContainer(dark));\n"
         "                canvas.drawRoundRect(bgRect, dp(15), dp(15), telegyouPill);\n"
         "                if (isPremiumMode) {\n"
         "                    canvas.save();\n"
         "                    canvas.translate(left - dp(3), cy - closeDrawable.getIntrinsicHeight() / 2f);\n"
         "                    closeDrawable.setColorFilter(new android.graphics.PorterDuffColorFilter(%sonPrimaryContainer(dark), PorterDuff.Mode.SRC_IN));\n"
         "                    closeDrawable.draw(canvas);\n"
         "                    canvas.restore();\n"
         "                }\n"
         "                return;\n"
         "            }\n"
         "            if (isPremiumMode) {\n                canvas.save();\n                int heightRect = dp(26);\n" % (DESIGN, T, T, T), 1),
        ("            if (child instanceof SimpleTextView && isPremiumMode) {\n",
         "            if (child instanceof SimpleTextView && isPremiumMode && !(%s)) {\n" % DESIGN, 1),
        ("        private boolean isPremiumMode = false;\n\n        public SlowModeBtn(",
         "        private boolean isPremiumMode = false;\n        private final Paint telegyouPill = new Paint(Paint.ANTI_ALIAS_FLAG);\n\n        public SlowModeBtn(", 1),
        ("        int padding = visible ? dp(slowModeButton.isPremiumMode ? 26 : 16) : 0;\n",
         "        int padding = visible ? dp(slowModeButton.isPremiumMode || %s ? 26 : 16) : 0;\n" % DESIGN, 1)])

    # Счётчик мог остаться больше нуля, когда отправлять уже нечего: верим самим сообщениям
    edit("messenger/SendMessagesHelper.java", [
        ("        return sendingMessagesIdDialogs.get(did, 0) > 0;\n",
         "        return sendingMessagesIdDialogs.get(did, 0) > 0 && telegyouHas(sendingMessages, did);\n", 1),
        ("        return uploadingMessagesIdDialogs.get(did, 0) > 0;\n    }\n",
         "        return uploadingMessagesIdDialogs.get(did, 0) > 0 && telegyouHas(uploadMessages, did);\n    }\n\n"
         "    /** Telegyou Lite: a counter left over from a lost message must not look like one still being sent. */\n"
         "    private static boolean telegyouHas(SparseArray<TLRPC.Message> messages, long did) {\n"
         "        for (int a = 0; a < messages.size(); a++) {\n"
         "            TLRPC.Message message = messages.valueAt(a);\n"
         "            if (message != null && MessageObject.getDialogId(message) == did) return true;\n"
         "        }\n"
         "        return false;\n"
         "    }\n", 1)])


def round_video(edit):
    RING = "canvas.drawArc(rect, -90, 360 * %s, false, Theme.chat_radialProgressPaint);"
    edit("ui/Cells/ChatMessageCell.java", [
        (RING % "audioProgress", "telegyouRing(canvas, audioProgress);", 2),
        (RING % "roundSeekbarOutProgress", "telegyouRing(canvas, roundSeekbarOutProgress);", 1),
        ("            Theme.chat_radialProgressPausedSeekbarPaint.setColor(Color.WHITE);\n",
         "            Theme.chat_radialProgressPausedSeekbarPaint.setColor(%s ? %sTelegyouTones.get(%sTelegyouTones.A1, 90) : Color.WHITE);\n" % (DESIGN, M, M), 1),
        ("        Theme.chat_radialProgressPaint.setStrokeWidth(paintWidth);\n    }\n\n    public void drawContent(Canvas canvas, boolean preview) {\n",
         "        Theme.chat_radialProgressPaint.setStrokeWidth(paintWidth);\n"
         "        telegyouRoundButton(canvas);\n"
         "    }\n\n"
         "    // Telegyou Lite: Material 3 wave and a play button for round videos\n"
         "    private %sTelegyouWave telegyouWave;\n"
         "    private boolean telegyouRoundPressed;\n\n"
         "    private void telegyouRing(Canvas canvas, float progress) {\n"
         "        final Paint paint = Theme.chat_radialProgressPaint;\n"
         "        if (!(%s)) {\n"
         "            canvas.drawArc(rect, -90, 360 * progress, false, paint);\n"
         "            return;\n"
         "        }\n"
         "        if (telegyouWave == null) telegyouWave = new %sTelegyouWave();\n"
         "        // Telegram's ring is 0x9f white, ours is a solid tone\n"
         "        telegyouWave.ring(canvas, rect, progress, 1f - roundToPauseProgress, Math.min(255, paint.getAlpha() * 255 / 0x9f), paint.getStrokeWidth() * 1.3f, 1f - roundToPauseProgress);\n"
         "    }\n\n"
         "    private boolean telegyouHasRoundButton() {\n"
         "        return currentMessageObject != null && currentMessageObject.type == MessageObject.TYPE_ROUND_VIDEO && !hasLinkPreview\n"
         "                && getVideoTranscriptionProgress() <= 0 && %s\n"
         "                && MediaController.getInstance().isPlayingMessage(currentMessageObject);\n"
         "    }\n\n"
         "    private void telegyouRoundButton(Canvas canvas) {\n"
         "        if (!telegyouHasRoundButton()) return;\n"
         "        %sTelegyouWave.button(canvas, photoImage.getCenterX(), photoImage.getImageY() + %sTelegyouWave.buttonOffset(), roundToPauseProgress, telegyouRoundPressed, roundProgressAlpha, Theme.isCurrentThemeDark());\n"
         "    }\n\n"
         "    private boolean telegyouRoundTouch(MotionEvent event) {\n"
         "        final int action = event.getActionMasked();\n"
         "        if (action == MotionEvent.ACTION_DOWN) {\n"
         "            telegyouRoundPressed = telegyouHasRoundButton() && %sTelegyouWave.onButton(photoImage.getCenterX(), photoImage.getImageY() + %sTelegyouWave.buttonOffset(), getEventX(event), getEventY(event));\n"
         "            if (telegyouRoundPressed) {\n"
         "                cancelCheckLongPress();\n"
         "                invalidate();\n"
         "            }\n"
         "            return telegyouRoundPressed;\n"
         "        }\n"
         "        if (!telegyouRoundPressed) return false;\n"
         "        if (action == MotionEvent.ACTION_UP || action == MotionEvent.ACTION_CANCEL) {\n"
         "            telegyouRoundPressed = false;\n"
         "            invalidate();\n"
         "            if (action == MotionEvent.ACTION_UP && telegyouHasRoundButton()\n"
         "                    && %sTelegyouWave.onButton(photoImage.getCenterX(), photoImage.getImageY() + %sTelegyouWave.buttonOffset(), getEventX(event), getEventY(event))) {\n"
         "                playSoundEffect(SoundEffectConstants.CLICK);\n"
         "                if (MediaController.getInstance().isMessagePaused()) {\n"
         "                    MediaController.getInstance().playMessage(currentMessageObject);\n"
         "                } else {\n"
         "                    MediaController.getInstance().pauseMessage(currentMessageObject);\n"
         "                }\n"
         "            }\n"
         "        }\n"
         "        return true;\n"
         "    }\n\n"
         "    public void drawContent(Canvas canvas, boolean preview) {\n" % (M, DESIGN, M, DESIGN, M, M, M, M, M, M), 1),
        ("        if (checkRoundSeekbar(event)) {\n            return true;\n        }\n",
         "        if (telegyouRoundTouch(event)) {\n            return true;\n        }\n\n"
         "        if (checkRoundSeekbar(event)) {\n            return true;\n        }\n", 1)])

    # То же кольцо в плавающем окошке
    edit("utils/pip/FloatingHost.java", [
        ("                " + RING % "progress" + "\n",
         "                if (%s) {\n"
         "                    if (telegyouWave == null) telegyouWave = new %sTelegyouWave();\n"
         "                    rect.inset(AndroidUtilities.dpf2(.5f), AndroidUtilities.dpf2(.5f));\n"
         "                    telegyouWave.ring(canvas, rect, progress, content.isPlaying() ? 1f : 0f, 255, AndroidUtilities.dpf2(3.5f), 1f);\n"
         "                } else {\n"
         "                    %s\n"
         "                }\n" % (DESIGN, M, RING % "progress"), 1),
        ("        final Runnable pollRunnable = this::invalidate;\n        private long lastSecureCheck;\n",
         "        final Runnable pollRunnable = this::invalidate;\n        private long lastSecureCheck;\n        private %sTelegyouWave telegyouWave;\n" % M, 1)])

    # Музыка в сообщениях: сыгранная часть волной, ползунок чертой
    edit("ui/Components/SeekBar.java", [
        ("        rect.set(thumbWidth / 2, height / 2 - lineHeight / 2, width - thumbWidth / 2, height / 2 + lineHeight / 2);\n"
         "        paint.setColor(selected ? backgroundSelectedColor : backgroundColor);\n",
         "        if ((timestamps == null || timestamps.isEmpty()) && %s) {\n"
         "            if (telegyouWave == null) telegyouWave = new %sTelegyouWave();\n"
         "            telegyouWave.line(canvas, thumbWidth / 2f, width - thumbWidth / 2f, height / 2f, getThumbX(),\n"
         "                    thumbWidth / 2f + bufferedProgress * (width - thumbWidth), pressed,\n"
         "                    selected ? backgroundSelectedColor : backgroundColor, selected ? backgroundSelectedColor : cacheColor, progressColor, circleColor);\n"
         "            if (alpha < 1) {\n"
         "                canvas.restore();\n"
         "            }\n"
         "            return;\n"
         "        }\n"
         "        rect.set(thumbWidth / 2, height / 2 - lineHeight / 2, width - thumbWidth / 2, height / 2 + lineHeight / 2);\n"
         "        paint.setColor(selected ? backgroundSelectedColor : backgroundColor);\n" % (DESIGN, M), 1),
        ("    private float alpha = 1f;\n\n    public SeekBar(View parent) {\n",
         "    private float alpha = 1f;\n    private %sTelegyouWave telegyouWave;\n\n    public SeekBar(View parent) {\n" % M, 1)])


def panels(edit):
    # Подсказки в чате: плотная «inverse surface» без стеклянной обводки
    edit("ui/Components/blur3/drawable/color/impl/BlurredBackgroundProviderImpl.java", [
        ("                final float alpha = LiteMode.isEnabled(LiteMode.FLAG_LIQUID_GLASS) ? 0.82f : 0.76f;\n",
         "                if (%s) return %sTelegyouTones.get(%sTelegyouTones.N1, isDark ? 28 : 20);\n"
         "                final float alpha = LiteMode.isEnabled(LiteMode.FLAG_LIQUID_GLASS) ? 0.82f : 0.76f;\n" % (DESIGN, M, M), 1),
        ("            .setStrokeColorTop(0x33FFFFFF, 0x33FFFFFF)\n            .setStrokeColorBottom(0x1AFFFFFF, 0x1AFFFFFF)\n            .setShadowColor(0x30333333, 0x30000000)\n",
         "            .setStrokeColorTop(%s ? 0 : 0x33FFFFFF, %s ? 0 : 0x33FFFFFF)\n"
         "            .setStrokeColorBottom(%s ? 0 : 0x1AFFFFFF, %s ? 0 : 0x1AFFFFFF)\n"
         "            .setShadowColor(0x30333333, 0x30000000)\n" % ((DESIGN,) * 4), 1)])


def speed(edit):
    # Цвет темы спрашивают сотни раз за кадр, и каждый раз палитра считалась заново
    edit("messenger/TelegyouExpressive.java", [
        ("    public static Integer overrideThemeColor(int key, boolean isDark) {\n",
         """    public static Integer overrideThemeColor(int key, boolean isDark) {
        if (!design()) return null;
        if (key < 0 || key >= Theme.colorsCount) return computeThemeColor(key, isDark);
        final int slot = isDark ? 1 : 0;
        final int mode = android.content.res.Resources.getSystem().getConfiguration().uiMode;
        final int in = TelegyouColors.get(TelegyouColors.IN), out = TelegyouColors.get(TelegyouColors.OUT);
        Snapshot s = SNAPSHOTS[slot];
        if (s == null || s.theme != TelegyouTheme.version || s.design != TelegyouDesignSwitch.version
                || s.mode != mode || s.in != in || s.out != out || s.values.length != Theme.colorsCount) {
            s = new Snapshot(mode, in, out);
            SNAPSHOTS[slot] = s;
        }
        final Object known = s.values[key];
        if (known != null) return known == Snapshot.NONE ? null : (Integer) known;
        final Integer color = computeThemeColor(key, isDark);
        s.values[key] = color != null ? color : Snapshot.NONE;
        return color;
    }

    /** Telegyou Lite: colours already worked out. Racing threads can only write the same value twice. */
    private static final class Snapshot {
        static final Object NONE = new Object();
        final int theme = TelegyouTheme.version, design = TelegyouDesignSwitch.version, mode, in, out;
        final Object[] values = new Object[Theme.colorsCount];
        Snapshot(int mode, int in, int out) {
            this.mode = mode;
            this.in = in;
            this.out = out;
        }
    }
    private static final Snapshot[] SNAPSHOTS = new Snapshot[2];

    private static Integer computeThemeColor(int key, boolean isDark) {
""", 1),
        # Карточки списков: имя класса каждой строки собиралось и сравнивалось по восемь раз на каждом кадре
        ("            String n = v.getClass().getSimpleName();\n            return n.contains(\"SettingsCell\")",
         "            final Boolean known = CARD_CELLS.get(v.getClass());\n"
         "            if (known != null) return known;\n"
         "            final boolean card = isCardName(v.getClass().getSimpleName());\n"
         "            CARD_CELLS.put(v.getClass(), card);\n"
         "            return card;\n"
         "        }\n\n"
         "        private static final java.util.concurrent.ConcurrentHashMap<Class<?>, Boolean> CARD_CELLS = new java.util.concurrent.ConcurrentHashMap<>();\n\n"
         "        private static boolean isCardName(String n) {\n"
         "            return n.contains(\"SettingsCell\")", 1),
        ("            View[] views = visibleRows(parent, n);\n            int g = AndroidUtilities.dp(1.8f);\n",
         "            boolean any = false;\n"
         "            for (int i = 0; i < n && !any; i++) any = isCardCell(parent.getChildAt(i));\n"
         "            if (!any) return;\n"
         "            View[] views = visibleRows(parent, n);\n            int g = AndroidUtilities.dp(1.8f);\n", 1)])

    # Форма аватарок: контур пересчитывался на каждом кадре для каждой аватарки
    edit("messenger/ImageReceiver.java", [
        ("canvas.drawPath(TelegyouCookie.set(roundPath, roundRect), roundPaint);", "canvas.drawPath(cookiePath.at(roundRect), roundPaint);", 2),
        ("    public boolean cookie;\n", "    public boolean cookie;\n    private final TelegyouCookie.Shape cookiePath = new TelegyouCookie.Shape();\n", 1)])
    edit("ui/Components/AvatarDrawable.java", [
        ("    private android.graphics.Path cookiePath;\n", "    private %sTelegyouCookie.Shape cookiePath;\n" % M, 1),
        ("cookiePath = new android.graphics.Path();", "cookiePath = new %sTelegyouCookie.Shape();" % M, 1),
        (M + "TelegyouCookie.set(cookiePath, AndroidUtilities.rectTmp)", "cookiePath.at(AndroidUtilities.rectTmp)", 1)])
    edit("ui/Components/VectorAvatarThumbDrawable.java", [
        (M + "TelegyouCookie.set(new android.graphics.Path(), gradientTools.bounds)", "cookiePath.at(gradientTools.bounds)", 1),
        ("    @Override\n    public void draw(@NonNull Canvas canvas) {\n",
         "    private final %sTelegyouCookie.Shape cookiePath = new %sTelegyouCookie.Shape();\n\n"
         "    @Override\n    public void draw(@NonNull Canvas canvas) {\n" % (M, M), 1)])

    # Время прочтения: файл рос вечно и целиком переписывался на каждое прочитанное сообщение
    edit("messenger/TelegyouReadTime.java", [
        ("                p.edit().putInt(\"m_\" + key, at).apply();\n", "                save(key, at);\n", 1),
        ("                        prefs().edit().putInt(\"m_\" + key, date).apply();\n", "                        save(key, date);\n", 1),
        ("        if (MEM.containsKey(key) || !IN_FLIGHT.add(key)) {\n            return;\n        }\n",
         "        if (MEM.containsKey(key) || IN_FLIGHT.contains(key)) {\n            return;\n        }\n"
         "        if (IN_FLIGHT.size() >= MAX_REQUESTS) {\n"
         "            // The newest are the ones on screen: when the line is full, the oldest leave it.\n"
         "            if (WAITING.size() >= 30) WAITING.pollFirst();\n"
         "            WAITING.addLast(() -> prefetch(account, msg, onReady));\n"
         "            return;\n"
         "        }\n"
         "        IN_FLIGHT.add(key);\n", 1),
        ("            ConnectionsManager.getInstance(account).sendRequest(req, (res, err) -> AndroidUtilities.runOnUIThread(() -> {\n                IN_FLIGHT.remove(key);\n",
         "            ConnectionsManager.getInstance(account).sendRequest(req, (res, err) -> AndroidUtilities.runOnUIThread(() -> {\n"
         "                IN_FLIGHT.remove(key);\n"
         "                AndroidUtilities.runOnUIThread(TelegyouReadTime::nextWaiting);\n", 1),
        ("    private static SharedPreferences prefs() {\n",
         """    // Telegyou Lite: a few requests at a time, one write for a batch, and only the latest marks are kept.
    private static final int MAX_REQUESTS = 3, KEEP = 300;
    private static final java.util.ArrayDeque<Runnable> WAITING = new java.util.ArrayDeque<>();
    private static final HashMap<String, Integer> UNSAVED = new HashMap<>();
    private static boolean pruned;

    private static void nextWaiting() {
        // Those already answered return at once and do not take a place.
        while (IN_FLIGHT.size() < MAX_REQUESTS && !WAITING.isEmpty()) WAITING.pollLast().run();
    }

    private static void save(String key, int date) {
        final boolean first;
        synchronized (UNSAVED) {
            first = UNSAVED.isEmpty();
            UNSAVED.put(key, date);
        }
        if (first) Utilities.globalQueue.postRunnable(TelegyouReadTime::flush, 3000);
    }

    private static void flush() {
        try {
            final SharedPreferences p = prefs();
            final SharedPreferences.Editor e = p.edit();
            if (!pruned) {
                pruned = true;
                final java.util.ArrayList<java.util.Map.Entry<String, ?>> marks = new java.util.ArrayList<>();
                for (java.util.Map.Entry<String, ?> x : p.getAll().entrySet()) {
                    if (x.getKey().startsWith("m_") && x.getValue() instanceof Integer) marks.add(x);
                }
                if (marks.size() > KEEP) {
                    java.util.Collections.sort(marks, (a, b) -> Integer.compare((Integer) b.getValue(), (Integer) a.getValue()));
                    for (int i = KEEP; i < marks.size(); i++) e.remove(marks.get(i).getKey());
                }
            }
            synchronized (UNSAVED) {
                for (java.util.Map.Entry<String, Integer> x : UNSAVED.entrySet()) e.putInt("m_" + x.getKey(), x.getValue());
                UNSAVED.clear();
            }
            e.apply();
        } catch (Throwable ignored) {
        }
    }

    private static SharedPreferences prefs() {
""", 1)])
