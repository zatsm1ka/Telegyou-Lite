package org.telegram.messenger;

/**
 * Telegyou Lite: what the slow mode timer of a chat should show. Plain logic, no Android classes.
 * The input used to stay locked for as long as a message hung in "sending": with a bad network that is forever.
 */
public final class TelegyouSlowMode {
    /** The same two marks ChatActivityEnterView keeps in slowModeTimer. */
    public static final int UPLOADING = Integer.MAX_VALUE, SENDING = Integer.MAX_VALUE - 1;
    /** After that a message that is only being sent no longer locks the input. An upload does: it can be cancelled there. */
    static final long STUCK_MS = 15000;

    private long sendingSince;
    /** Seconds to show. */
    public int left;
    /** The message is gone from the queue: the server knows the new date better. */
    public boolean refresh;

    /**
     * @param free     admins, boosters and chats without slow mode
     * @param seconds  the slow mode interval
     * @param nextDate when the next message is allowed, server time
     * @param timer    the previous value
     * @return the new slowModeTimer, 0 unlocks the input
     */
    public int next(boolean free, int seconds, int nextDate, int timer, int serverTime, boolean uploading, boolean sending, long now) {
        left = 0;
        refresh = false;
        if (free) {
            sendingSince = 0;
            return 0;
        }
        if (seconds != 0 && nextDate <= serverTime && (uploading || sending)) {
            if (uploading) sendingSince = 0;
            else if (sendingSince == 0) sendingSince = now;
            if (!uploading && now - sendingSince >= STUCK_MS) return 0;
            left = seconds;
            return uploading ? UPLOADING : SENDING;
        }
        sendingSince = 0;
        if (timer >= SENDING) {
            timer = nextDate;
            refresh = true;
        }
        left = timer - serverTime;
        if (timer == 0 || left <= 0) {
            left = 0;
            return 0;
        }
        return timer;
    }

    /** The timer changes once a second, so it is redrawn once a second and not ten times. */
    public static long delay(int timer, long now) {
        return timer >= SENDING ? 400 : Math.max(50, 1010 - now % 1000);
    }
}
