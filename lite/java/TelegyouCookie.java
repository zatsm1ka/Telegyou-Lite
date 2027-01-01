package org.telegram.messenger;

import android.graphics.Matrix;
import android.graphics.Path;
import android.graphics.RectF;

/** Telegyou Lite: the chosen avatar shape. A "cookie" with twelve soft scallops, a soft square or a plain circle. */
public final class TelegyouCookie {
    private static final int SCALLOPS = 12, POINTS = 144;
    private static final float DEPTH = .035f;
    private static final Path UNIT = new Path();
    private static final Path SQUARE = new Path();

    static {
        for (int i = 0; i < POINTS; i++) {
            double a = 2 * Math.PI * i / POINTS;
            double r = 1 - DEPTH + DEPTH * Math.cos(SCALLOPS * a);
            float x = (float) (Math.sin(a) * r), y = (float) (-Math.cos(a) * r);
            if (i == 0) UNIT.moveTo(x, y); else UNIT.lineTo(x, y);
        }
        UNIT.close();
        SQUARE.addRoundRect(new RectF(-1, -1, 1, 1), .56f, .56f, Path.Direction.CW);
    }

    private TelegyouCookie() {}

    /** Turbo keeps the plain circle: it is the cheapest to draw. */
    public static boolean on() {
        return TelegyouLitePrefs.avatarShape() != TelegyouLitePrefs.SHAPE_CIRCLE && !TelegyouLitePrefs.turbo();
    }

    /** Only full circles become cookies: forums and communities keep their own shapes. */
    public static boolean fits(RectF rect, int radius) {
        return on() && radius * 2 >= rect.width() * .9f;
    }

    /** The outline in place. It is rebuilt only when the avatar moves, resizes or changes its shape. */
    public static final class Shape extends Path {
        private float l, t, r, b;
        private int shape = -1;

        public Path at(RectF rect) {
            int now = TelegyouLitePrefs.avatarShape();
            if (shape != now || l != rect.left || t != rect.top || r != rect.right || b != rect.bottom) {
                TelegyouCookie.set(this, rect);
                shape = now;
                l = rect.left;
                t = rect.top;
                r = rect.right;
                b = rect.bottom;
            }
            return this;
        }
    }

    private static Path set(Path out, RectF rect) {
        Matrix m = new Matrix();
        m.setScale(rect.width() / 2f, rect.height() / 2f);
        m.postTranslate(rect.centerX(), rect.centerY());
        (TelegyouLitePrefs.avatarShape() == TelegyouLitePrefs.SHAPE_SQUARE ? SQUARE : UNIT).transform(m, out);
        return out;
    }
}
