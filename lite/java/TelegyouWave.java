package org.telegram.messenger;

import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RectF;
import android.os.SystemClock;

/**
 * Telegyou Lite: Material 3 wavy progress, round and straight, and the play button of round videos.
 * The wave is rebuilt at most twenty times a second. In Turbo it stands still.
 */
public final class TelegyouWave {
    private static final int TICK_MS = 50, TURN_MS = 2400;
    private static final Paint LINE = new Paint(Paint.ANTI_ALIAS_FLAG), FILL = new Paint(Paint.ANTI_ALIAS_FLAG);
    private static final Path ICON = new Path();
    private static final RectF BOX = new RectF();

    static {
        LINE.setStyle(Paint.Style.STROKE);
        LINE.setStrokeCap(Paint.Cap.ROUND);
    }

    private final Path path = new Path();
    private final RectF arc = new RectF();
    private float x, y, r, a, end = -1;
    private int phase;

    private static float clamp(float v) { return v < 0 ? 0 : v > 1 ? 1 : v; }

    /**
     * @param rect  the circle the plain ring would follow
     * @param amp   1 while playing, 0 on pause: the wave settles into a smooth line
     * @param track how visible the remaining part is, 0..1
     */
    public void ring(Canvas canvas, RectF rect, float progress, float amp, int alpha, float width, float track) {
        progress = clamp(progress);
        amp = clamp(amp);
        float height = AndroidUtilities.dpf2(2.6f);
        float cx = rect.centerX(), cy = rect.centerY(), radius = rect.width() / 2f - height * amp;
        if (radius <= 0 || alpha <= 0) return;
        arc.set(cx - radius, cy - radius, cx + radius, cy + radius);
        LINE.setStrokeWidth(width);
        float sweep = 360 * progress;
        float gap = (float) Math.toDegrees((width + AndroidUtilities.dpf2(4)) / radius);
        if (track > 0 && 360 - sweep > gap * 4) {
            LINE.setColor(0xFFFFFFFF);
            LINE.setAlpha((int) (alpha * .34f * clamp(track)));
            canvas.drawArc(arc, -90 + sweep + gap, 360 - sweep - gap * 2, false, LINE);
        }
        if (sweep <= 0) return;
        LINE.setColor(TelegyouTones.get(TelegyouTones.A1, 80));
        LINE.setAlpha(alpha);
        // The first and the last moments are too short for a wave.
        float h = height * amp * clamp(sweep / 30f);
        if (h < .5f) {
            canvas.drawArc(arc, -90, sweep, false, LINE);
            return;
        }
        int now = TelegyouLitePrefs.turbo() ? 0 : (int) (SystemClock.uptimeMillis() % TURN_MS / TICK_MS);
        // Both ends of the step are checked, so a seek backwards rebuilds the wave at once.
        if (now != phase || cx != x || cy != y || radius != r || h != a || Math.abs(sweep - end) > .5f) {
            phase = now;
            x = cx;
            y = cy;
            r = radius;
            a = h;
            end = sweep;
            int waves = Math.max(6, (int) Math.round(2 * Math.PI * radius / AndroidUtilities.dp(26)));
            double shift = 2 * Math.PI * now * TICK_MS / TURN_MS;
            int steps = Math.max(2, (int) Math.ceil(sweep / 360f * waves * 16));
            path.rewind();
            for (int i = 0; i <= steps; i++) {
                double t = Math.toRadians(sweep * i / steps);
                double d = radius + h * Math.sin(waves * t - shift);
                float px = (float) (cx + Math.sin(t) * d), py = (float) (cy - Math.cos(t) * d);
                if (i == 0) path.moveTo(px, py); else path.lineTo(px, py);
            }
        }
        canvas.drawPath(path, LINE);
    }

    /** A seek bar: the played part is a still wave, then a gap, a vertical handle and a straight track. */
    public void line(Canvas canvas, float left, float right, float cy, float thumb, float buffered, boolean pressed,
                     int trackColor, int bufferColor, int color, int thumbColor) {
        float width = AndroidUtilities.dpf2(3), gap = AndroidUtilities.dpf2(pressed ? 5 : 6) + width / 2f;
        LINE.setStrokeWidth(width);
        if (right > thumb + gap) {
            LINE.setColor(trackColor);
            canvas.drawLine(thumb + gap, cy, right, cy, LINE);
            if (buffered > thumb + gap) {
                LINE.setColor(bufferColor);
                canvas.drawLine(thumb + gap, cy, Math.min(right, buffered), cy, LINE);
            }
        }
        float stop = thumb - gap;
        if (stop > left) {
            LINE.setColor(color);
            float h = AndroidUtilities.dpf2(pressed ? 1.2f : 2.2f) * clamp((stop - left) / AndroidUtilities.dp(16));
            if (left != x || cy != y || h != a || Math.abs(stop - end) > .5f) {
                x = left;
                y = cy;
                a = h;
                end = stop;
                float wave = AndroidUtilities.dpf2(18);
                int steps = Math.max(2, (int) Math.ceil((stop - left) / wave * 16));
                path.rewind();
                for (int i = 0; i <= steps; i++) {
                    float px = left + (stop - left) * i / steps;
                    float py = cy + (float) Math.sin((px - left) / wave * 2 * Math.PI) * h;
                    if (i == 0) path.moveTo(px, py); else path.lineTo(px, py);
                }
            }
            canvas.drawPath(path, LINE);
        }
        float w = AndroidUtilities.dpf2(pressed ? 1.25f : 2), half = AndroidUtilities.dpf2(pressed ? 9.5f : 8);
        BOX.set(thumb - w, cy - half, thumb + w, cy + half);
        FILL.setColor(thumbColor);
        canvas.drawRoundRect(BOX, w, w, FILL);
    }

    // ---- Play and pause at the top of a round video ----

    /** From the top of the circle: below the seek ring that appears on pause. */
    public static float buttonOffset() { return AndroidUtilities.dpf2(57); }

    public static boolean onButton(float cx, float cy, float tx, float ty) {
        float half = AndroidUtilities.dpf2(26);
        return Math.abs(tx - cx) <= half && Math.abs(ty - cy) <= half;
    }

    /** @param paused 0 a rounded square with a pause sign, 1 a circle with a play sign */
    public static void button(Canvas canvas, float cx, float cy, float paused, boolean pressed, float alpha, boolean dark) {
        alpha = clamp(alpha);
        paused = clamp(paused);
        if (alpha <= 0) return;
        float half = AndroidUtilities.dpf2(pressed ? 20 : 22);
        float corner = AndroidUtilities.lerp(AndroidUtilities.dpf2(pressed ? 10 : 14), half, paused);
        BOX.set(cx - half, cy - half, cx + half, cy + half);
        FILL.setColor(TelegyouTones.primaryContainer(dark));
        FILL.setAlpha((int) (242 * alpha));
        canvas.drawRoundRect(BOX, corner, corner, FILL);
        FILL.setColor(TelegyouTones.onPrimaryContainer(dark));
        if (paused < 1) {
            FILL.setAlpha((int) (255 * alpha * (1 - paused)));
            float w = AndroidUtilities.dpf2(2.25f), h = AndroidUtilities.dpf2(7.5f), dx = AndroidUtilities.dpf2(4.25f);
            for (int side = -1; side <= 1; side += 2) {
                BOX.set(cx + dx * side - w, cy - h, cx + dx * side + w, cy + h);
                canvas.drawRoundRect(BOX, w * .6f, w * .6f, FILL);
            }
        }
        if (paused > 0) {
            FILL.setAlpha((int) (255 * alpha * paused));
            float h = AndroidUtilities.dpf2(8) * (.6f + .4f * paused), shift = h * .28f;
            ICON.rewind();
            ICON.moveTo(cx - h * .8f + shift, cy - h);
            ICON.lineTo(cx + h * .8f + shift, cy);
            ICON.lineTo(cx - h * .8f + shift, cy + h);
            ICON.close();
            canvas.drawPath(ICON, FILL);
        }
    }
}
