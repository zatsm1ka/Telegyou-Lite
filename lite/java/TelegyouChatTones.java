package org.telegram.messenger;

import android.graphics.Color;

import androidx.core.graphics.ColorUtils;

import org.telegram.ui.ActionBar.Theme;

/**
 * Telegyou Lite 1.2: the chat itself on Material 3 roles. Bubbles, the header and the input already were,
 * but players, files, replies, reactions, service messages and keyboards kept Telegram's own blue and green.
 * Results are cached by TelegyouExpressive.overrideThemeColor. Never call Theme.getColor from here.
 */
final class TelegyouChatTones {
    private TelegyouChatTones() {}

    /** Same role in both kinds of bubbles: incoming key, outgoing key. */
    private static final int[][] ACCENT = {
            {Theme.key_chat_inForwardedNameText, Theme.key_chat_outForwardedNameText},
            {Theme.key_chat_inViaBotNameText, Theme.key_chat_outViaBotNameText},
            {Theme.key_chat_inSiteNameText, Theme.key_chat_outSiteNameText},
            {Theme.key_chat_inContactNameText, Theme.key_chat_outContactNameText},
            {Theme.key_chat_inPreviewLine, Theme.key_chat_outPreviewLine},
            {Theme.key_chat_inPreviewInstantText, Theme.key_chat_outPreviewInstantText},
            {Theme.key_chat_inInstant, Theme.key_chat_outInstant},
            {Theme.key_chat_inInstantSelected, Theme.key_chat_outInstantSelected},
            {Theme.key_chat_inQuote, Theme.key_chat_outQuote},
            {Theme.key_chat_inFileNameText, Theme.key_chat_outFileNameText},
            {Theme.key_chat_inAudioTitleText, Theme.key_chat_outAudioTitleText},
            {Theme.key_chat_inAudioSeekbarFill, Theme.key_chat_outAudioSeekbarFill},
            {Theme.key_chat_inVoiceSeekbarFill, Theme.key_chat_outVoiceSeekbarFill},
            {Theme.key_chat_inLoader, Theme.key_chat_outLoader},
            {Theme.key_chat_inLoaderSelected, Theme.key_chat_outLoaderSelected},
            {Theme.key_chat_inContactBackground, Theme.key_chat_outContactBackground},
            {Theme.key_chat_inReactionButtonBackground, Theme.key_chat_outReactionButtonBackground},
            {Theme.key_chat_inReactionButtonText, Theme.key_chat_outReactionButtonText},
            {Theme.key_chat_TextSelectionCursor, Theme.key_chat_outTextSelectionCursor},
            {-1, Theme.key_chat_outReplyLine2},
    };
    private static final int[][] ON_ACCENT = {
            {Theme.key_chat_inMediaIcon, Theme.key_chat_outMediaIcon},
            {Theme.key_chat_inMediaIconSelected, Theme.key_chat_outMediaIconSelected},
            {Theme.key_chat_inAudioProgress, Theme.key_chat_outAudioProgress},
            {Theme.key_chat_inAudioSelectedProgress, Theme.key_chat_outAudioSelectedProgress},
            {Theme.key_chat_inFileProgress, Theme.key_chat_outFileProgress},
            {Theme.key_chat_inFileProgressSelected, Theme.key_chat_outFileProgressSelected},
            {Theme.key_chat_inContactIcon, Theme.key_chat_outContactIcon},
            {Theme.key_chat_inReactionButtonTextSelected, Theme.key_chat_outReactionButtonTextSelected},
    };
    private static final int[][] QUIET = {
            {Theme.key_chat_inAdminText, Theme.key_chat_outAdminText},
            {Theme.key_chat_inAdminSelectedText, Theme.key_chat_outAdminSelectedText},
            {Theme.key_chat_inViews, Theme.key_chat_outViews},
            {Theme.key_chat_inViewsSelected, Theme.key_chat_outViewsSelected},
            {Theme.key_chat_inMenu, Theme.key_chat_outMenu},
            {Theme.key_chat_inMenuSelected, Theme.key_chat_outMenuSelected},
            {Theme.key_chat_inTimeSelectedText, Theme.key_chat_outTimeSelectedText},
            {Theme.key_chat_inSentClock, Theme.key_chat_outSentClock},
            {Theme.key_chat_inSentClockSelected, Theme.key_chat_outSentClockSelected},
            {Theme.key_chat_inReplyMediaMessageText, Theme.key_chat_outReplyMediaMessageText},
            {Theme.key_chat_inReplyMediaMessageSelectedText, Theme.key_chat_outReplyMediaMessageSelectedText},
            {Theme.key_chat_inContactPhoneText, Theme.key_chat_outContactPhoneText},
            {Theme.key_chat_inContactPhoneSelectedText, Theme.key_chat_outContactPhoneSelectedText},
            {Theme.key_chat_inAudioPerformerText, Theme.key_chat_outAudioPerformerText},
            {Theme.key_chat_inAudioPerformerSelectedText, Theme.key_chat_outAudioPerformerSelectedText},
            {Theme.key_chat_inAudioDurationText, Theme.key_chat_outAudioDurationText},
            {Theme.key_chat_inAudioDurationSelectedText, Theme.key_chat_outAudioDurationSelectedText},
            {Theme.key_chat_inFileInfoText, Theme.key_chat_outFileInfoText},
            {Theme.key_chat_inFileInfoSelectedText, Theme.key_chat_outFileInfoSelectedText},
            {Theme.key_chat_inVenueInfoText, Theme.key_chat_outVenueInfoText},
            {Theme.key_chat_inVenueInfoSelectedText, Theme.key_chat_outVenueInfoSelectedText},
            {Theme.key_chat_inLocationIcon, Theme.key_chat_outLocationIcon},
            {-1, Theme.key_chat_outSentCheckSelected},
            {-1, Theme.key_chat_outSentCheckReadSelected},
    };
    /** Empty tracks and tiles. */
    private static final int[][] TRACK = {
            {Theme.key_chat_inAudioSeekbar, Theme.key_chat_outAudioSeekbar},
            {Theme.key_chat_inAudioSeekbarSelected, Theme.key_chat_outAudioSeekbarSelected},
            {Theme.key_chat_inVoiceSeekbar, Theme.key_chat_outVoiceSeekbar},
            {Theme.key_chat_inVoiceSeekbarSelected, Theme.key_chat_outVoiceSeekbarSelected},
            {Theme.key_chat_inFileBackground, Theme.key_chat_outFileBackground},
            {Theme.key_chat_inFileBackgroundSelected, Theme.key_chat_outFileBackgroundSelected},
            {Theme.key_chat_inLocationBackground, -1},
    };
    private static final int[][] BUFFER = {{Theme.key_chat_inAudioCacheSeekbar, Theme.key_chat_outAudioCacheSeekbar}};
    private static final int[][] SELECTION = {
            {Theme.key_chat_inTextSelectionHighlight, Theme.key_chat_outTextSelectionHighlight},
            {Theme.key_chat_linkSelectBackground, Theme.key_chat_outLinkSelectBackground},
    };

    /** Everything around the bubbles. */
    private static final int[] PRIMARY = {
            Theme.key_chat_status, Theme.key_chat_stickerReplyLine, Theme.key_chat_stickerReplyNameText,
            Theme.key_chat_stickerNameText, Theme.key_chat_stickerViaBotNameText, Theme.key_chat_serviceLink,
            Theme.key_chat_replyPanelIcons, Theme.key_chat_replyPanelName, Theme.key_chat_replyPanelLine,
            Theme.key_chat_messagePanelCursor, Theme.key_chat_recordVoiceCancel, Theme.key_chat_fieldOverlayText,
            Theme.key_chat_addContact, Theme.key_chat_searchPanelIcons, Theme.key_chat_searchPanelText,
            Theme.key_chat_botSwitchToInlineText, Theme.key_chat_recordedVoiceBackground,
            Theme.key_chat_goDownButtonCounterBackground, Theme.key_chat_reactionServiceButtonBackgroundSelected,
            Theme.key_chat_emojiPanelStickerPackSelectorLine, Theme.key_chat_emojiPanelStickerSetNameHighlight,
            Theme.key_chat_emojiPanelNewTrending, Theme.key_chat_attachActiveTab, Theme.key_chat_attachCheckBoxBackground,
            Theme.key_player_buttonActive
    };
    private static final int[] ON_PRIMARY = {
            Theme.key_chat_recordedVoicePlayPause, Theme.key_chat_recordedVoiceProgressInner,
            Theme.key_chat_messagePanelVoiceDuration, Theme.key_chat_goDownButtonCounter,
            Theme.key_chat_reactionServiceButtonTextSelected, Theme.key_chat_attachCheckBoxCheck
    };
    private static final int[] INK = {
            Theme.key_chat_serviceIcon, Theme.key_chat_stickerReplyMessageText, Theme.key_chat_botButtonText,
            Theme.key_chat_emojiPanelTrendingTitle, Theme.key_player_actionBarTitle, Theme.key_player_button,
            Theme.key_glass_defaultText
    };
    private static final int[] MUTED = {
            Theme.key_glass_defaultIcon, Theme.key_chat_replyPanelClose, Theme.key_chat_topPanelClose,
            Theme.key_chat_messagePanelCancelInlineBot, Theme.key_chat_messagePanelVoiceDelete, Theme.key_chat_messagePanelVoiceLock,
            Theme.key_chat_recordTime, Theme.key_chat_muteIcon, Theme.key_chat_lockIcon,
            Theme.key_chat_emojiSearchIcon, Theme.key_chat_emojiPanelEmptyText, Theme.key_chat_emojiPanelIcon,
            Theme.key_chat_emojiBottomPanelIcon, Theme.key_chat_emojiPanelBackspace, Theme.key_chat_emojiPanelStickerSetName,
            Theme.key_chat_emojiPanelStickerSetNameIcon, Theme.key_chat_emojiPanelTrendingDescription,
            Theme.key_chat_inlineResultIcon, Theme.key_chat_attachUnactiveTab, Theme.key_chat_attachEmptyImage,
            Theme.key_chat_attachPermissionImage, Theme.key_chat_attachPermissionText,
            Theme.key_player_actionBarSubtitle, Theme.key_player_actionBarItems, Theme.key_player_time
    };
    private static final int[] TONAL = {
            Theme.key_chat_botKeyboardButtonBackground, Theme.key_chat_unreadMessagesStartBackground,
            Theme.key_chat_emojiPanelStickerPackSelector, Theme.key_player_progressBackground
    };
    private static final int[] ON_TONAL = {
            Theme.key_chat_botKeyboardButtonText, Theme.key_chat_unreadMessagesStartText,
            Theme.key_chat_unreadMessagesStartArrowIcon, Theme.key_chat_emojiPanelIconSelected
    };

    private static boolean has(int[] keys, int key) {
        for (int k : keys) if (k == key) return true;
        return false;
    }

    /** 1 incoming, 2 outgoing, 0 not here. */
    private static int side(int[][] pairs, int key) {
        for (int[] p : pairs) {
            if (p[0] == key) return 1;
            if (p[1] == key) return 2;
        }
        return 0;
    }

    /** With a hand-picked bubble colour these would clash, so that side keeps Telegram's own colours. */
    private static boolean custom(int side) {
        return TelegyouColors.get(side == 2 ? TelegyouColors.OUT : TelegyouColors.IN) != 0;
    }

    static Integer override(int key, boolean dark) {
        int side = side(ACCENT, key);
        if (side != 0) return custom(side) ? null : (Integer) TelegyouTones.primary(dark);
        side = side(ON_ACCENT, key);
        if (side != 0) return custom(side) ? null : (Integer) TelegyouTones.onPrimary(dark);
        side = side(QUIET, key);
        if (side != 0) {
            return custom(side) ? null : (Integer) (side == 2
                    ? TelegyouTones.get(TelegyouTones.A2, dark, 82, 30) : TelegyouTones.onSurfaceVariant(dark));
        }
        side = side(TRACK, key);
        if (side != 0) {
            return custom(side) ? null : (Integer) (side == 2
                    ? TelegyouTones.get(TelegyouTones.A1, dark, 45, 78) : TelegyouTones.get(TelegyouTones.A2, dark, 35, 85));
        }
        side = side(BUFFER, key);
        if (side != 0) {
            return custom(side) ? null : (Integer) (side == 2
                    ? TelegyouTones.get(TelegyouTones.A1, dark, 55, 68) : TelegyouTones.get(TelegyouTones.A2, dark, 48, 74));
        }
        side = side(SELECTION, key);
        if (side != 0) return custom(side) ? null : (Integer) ColorUtils.setAlphaComponent(TelegyouTones.primary(dark), 0x48);

        if (has(PRIMARY, key)) return TelegyouTones.primary(dark);
        if (has(ON_PRIMARY, key)) return TelegyouTones.onPrimary(dark);
        if (has(INK, key)) return TelegyouTones.onSurface(dark);
        if (has(MUTED, key)) return TelegyouTones.onSurfaceVariant(dark);
        if (has(TONAL, key)) return TelegyouTones.secondaryContainer(dark);
        if (has(ON_TONAL, key)) return TelegyouTones.onSecondaryContainer(dark);
        if (key == Theme.key_chat_botKeyboardButtonBackgroundPressed || key == Theme.key_player_progressCachedBackground)
            return TelegyouTones.get(TelegyouTones.A2, dark, 42, 76);
        if (key == Theme.key_chat_recordedVoiceProgress) return TelegyouTones.get(TelegyouTones.A1, dark, 55, 70);
        if (key == Theme.key_chat_recordedVoiceDarkerBackground) return TelegyouTones.get(TelegyouTones.A1, dark, 70, 30);
        if (key == Theme.key_chat_goDownButton || key == Theme.key_player_background
                || key == Theme.key_chat_messagePanelVoiceLockBackground) return TelegyouTones.containerHigh(dark);
        if (key == Theme.key_chat_emojiPanelBackground || key == Theme.key_chat_stickersHintPanel) return TelegyouTones.container(dark);
        if (key == Theme.key_chat_emojiSearchBackground) return TelegyouTones.containerHighest(dark);
        if (key == Theme.key_chat_emojiPanelShadowLine) return Color.TRANSPARENT;
        if (key == Theme.key_chat_textSelectBackground) return ColorUtils.setAlphaComponent(TelegyouTones.primary(dark), 0x48);
        if (key == Theme.key_chat_selectedBackground) return ColorUtils.setAlphaComponent(TelegyouTones.primary(dark), 0x30);
        return null;
    }
}
