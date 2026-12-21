package org.openaok.game;

import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Bitmap;
import android.graphics.Color;
import android.graphics.Matrix;
import android.graphics.Outline;
import android.graphics.Typeface;
import android.graphics.drawable.BitmapDrawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.text.TextUtils;
import android.view.DisplayCutout;
import android.view.Gravity;
import android.view.View;
import android.view.ViewOutlineProvider;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.TextView;

/**
 * What the launcher shows: the app's name over a card for each game, with the
 * picture of its own main menu, or over words and how far some work is; and a
 * row of buttons below. CopyActivity says what it holds.
 */
final class LauncherView extends LinearLayout {
    private static final int kGold = Color.rgb(230, 200, 120);
    private static final int kPale = Color.rgb(205, 190, 160);
    private static final int kDim = Color.rgb(140, 124, 98);
    private static final int kEdge = Color.rgb(150, 120, 66);
    // The part of the menu's picture a card shows, from its top left: this many
    // of its pixels across.
    private static final float kArtAcross = 440f;

    /** A game's card. */
    final class Card extends FrameLayout {
        private final ImageView art;
        private final ImageView icon;
        private final TextView name;
        private final TextView line;

        private Card(Context context) {
            super(context);
            final float corner = dp(14);
            setClipToOutline(true);
            setOutlineProvider(new ViewOutlineProvider() {
                @Override
                public void getOutline(View view, Outline outline) {
                    outline.setRoundRect(0, 0, view.getWidth(), view.getHeight(), corner);
                }
            });
            setBackground(plate(Color.rgb(38, 29, 19), Color.TRANSPARENT, corner));
            art = new ImageView(context);
            art.setScaleType(ImageView.ScaleType.MATRIX);
            addView(art, new LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT));

            // The words, over the picture darkened toward its foot.
            final LinearLayout foot = new LinearLayout(context);
            foot.setGravity(Gravity.CENTER_VERTICAL);
            foot.setPadding(dp(14), dp(30), dp(14), dp(10));
            foot.setBackground(new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,
                new int[] {0x00100B06, 0xD8100B06, 0xF6100B06}));
            icon = new ImageView(context);
            foot.addView(icon, new LinearLayout.LayoutParams(dp(52), dp(52)));
            final LinearLayout words = new LinearLayout(context);
            words.setOrientation(LinearLayout.VERTICAL);
            words.setPadding(dp(12), 0, 0, 0);
            name = text(context, 20, kGold);
            name.setTypeface(Typeface.create(Typeface.SERIF, Typeface.BOLD));
            name.setSingleLine(true);
            name.setEllipsize(TextUtils.TruncateAt.END);
            line = text(context, 13, kPale);
            line.setMaxLines(2);
            words.addView(name);
            words.addView(line);
            foot.addView(words, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1));
            addView(foot, new LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT, Gravity.BOTTOM));

            setForeground(new RippleDrawable(ColorStateList.valueOf(0x55FFD673),
                plate(Color.TRANSPARENT, kEdge, corner), plate(Color.WHITE, Color.TRANSPARENT, corner)));
            setFocusable(true);
        }

        @Override
        protected void onLayout(boolean changed, int l, int t, int r, int b) {
            super.onLayout(changed, l, t, r, b);
            if (art.getDrawable() == null) return;
            // As much of the picture as fills the card, from its top left.
            final float across = Math.min(art.getDrawable().getIntrinsicWidth(), kArtAcross);
            final float scale = Math.max((r - l) / across, (float) (b - t) / art.getDrawable().getIntrinsicHeight());
            final Matrix matrix = new Matrix();
            matrix.setScale(scale, scale);
            art.setImageMatrix(matrix);
        }

        // `ready` when it can be played; pictures may be null.
        void show(String title, String words, Bitmap picture, Bitmap helmet, boolean ready) {
            name.setText(title);
            line.setText(words);
            setContentDescription(title + ". " + words);
            art.setImageDrawable(picture == null ? null : plain(picture));
            if (helmet != null) {
                // An icon of a few dozen pixels, kept sharp as it grows.
                final BitmapDrawable drawable = plain(helmet);
                drawable.setFilterBitmap(false);
                icon.setImageDrawable(drawable);
            }
            icon.setVisibility(helmet != null ? VISIBLE : GONE);
            art.setAlpha(ready ? 1f : 0.35f);
            name.setAlpha(ready ? 1f : 0.7f);
        }
    }

    final Card kings;
    final Card conquerors;
    final Card clones;
    private final LinearLayout cards;
    private final TextView note;
    private final ScrollView work;
    private final TextView words;
    private final ProgressBar bar;
    private final LinearLayout actions;
    private final LinearLayout tools;

    LauncherView(Context context, String version) {
        super(context);
        setOrientation(VERTICAL);
        setBackground(new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,
            new int[] {Color.rgb(46, 33, 20), Color.rgb(17, 12, 7), Color.rgb(8, 6, 4)}));
        pad(0, 0);

        final LinearLayout head = new LinearLayout(context);
        head.setGravity(Gravity.CENTER_VERTICAL);
        final TextView title = text(context, 21, kGold);
        title.setText(context.getApplicationInfo().labelRes);
        title.setTypeface(Typeface.create(Typeface.SERIF, Typeface.BOLD));
        title.setLetterSpacing(0.06f);
        head.addView(title);
        note = text(context, 14, kPale);
        note.setGravity(Gravity.END);
        note.setPadding(dp(16), 0, 0, 0);
        head.addView(note, new LayoutParams(0, LayoutParams.WRAP_CONTENT, 1));
        addView(head);
        final View rule = new View(context);
        rule.setBackground(new GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT,
            new int[] {kEdge, 0x00967842}));
        final LayoutParams line = new LayoutParams(LayoutParams.MATCH_PARENT, dp(1));
        line.setMargins(0, dp(6), 0, dp(10));
        addView(rule, line);

        cards = new LinearLayout(context);
        kings = new Card(context);
        conquerors = new Card(context);
        clones = new Card(context);
        for (Card card : new Card[] {kings, conquerors, clones}) {
            final LayoutParams place = new LayoutParams(0, LayoutParams.MATCH_PARENT, 1);
            if (card != kings) place.setMarginStart(dp(14));
            cards.addView(card, place);
        }
        addView(cards, new LayoutParams(LayoutParams.MATCH_PARENT, 0, 1));

        final LinearLayout column = new LinearLayout(context);
        column.setOrientation(VERTICAL);
        column.setGravity(Gravity.CENTER);
        words = text(context, 18, kGold);
        words.setGravity(Gravity.CENTER);
        column.addView(words);
        bar = new ProgressBar(context, null, android.R.attr.progressBarStyleHorizontal);
        bar.setMax(1000);
        bar.setProgressTintList(ColorStateList.valueOf(kGold));
        final LayoutParams across = new LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT);
        across.setMargins(dp(40), dp(14), dp(40), 0);
        column.addView(bar, across);
        actions = new LinearLayout(context);
        actions.setGravity(Gravity.CENTER);
        actions.setPadding(0, dp(16), 0, 0);
        column.addView(actions);
        work = new ScrollView(context);
        work.setFillViewport(true);
        work.addView(column);
        addView(work, new LayoutParams(LayoutParams.MATCH_PARENT, 0, 1));

        tools = new LinearLayout(context);
        tools.setGravity(Gravity.CENTER_VERTICAL);
        tools.setPadding(0, dp(10), 0, 0);
        final TextView build = text(context, 11, kDim);
        build.setText(version);
        build.setGravity(Gravity.END);
        tools.addView(build, new LayoutParams(0, LayoutParams.WRAP_CONTENT, 1));
        addView(tools);
        setOnApplyWindowInsetsListener((view, insets) -> {
            final DisplayCutout cutout = insets.getDisplayCutout();
            pad(cutout == null ? 0 : cutout.getSafeInsetLeft(), cutout == null ? 0 : cutout.getSafeInsetRight());
            return insets;
        });
    }

    // The cards of this app's games, the rest hidden.
    void only(Card[] shown) {
        boolean first = true;
        for (Card card : new Card[] {kings, conquerors, clones}) {
            final boolean on = java.util.Arrays.asList(shown).contains(card);
            card.setVisibility(on ? VISIBLE : GONE);
            if (on) {
                ((LayoutParams) card.getLayoutParams()).setMarginStart(first ? 0 : dp(14));
                first = false;
            }
        }
    }

    private void pad(int left, int right) {
        setPadding(Math.max(dp(20), left + dp(8)), dp(12), Math.max(dp(20), right + dp(8)), dp(12));
    }

    private int dp(float value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    private BitmapDrawable plain(Bitmap picture) {
        picture.setDensity(Bitmap.DENSITY_NONE);   // its own pixels, whatever the screen's
        return new BitmapDrawable(getResources(), picture);
    }

    private static TextView text(Context context, int size, int colour) {
        final TextView view = new TextView(context);
        view.setTextSize(size);
        view.setTextColor(colour);
        return view;
    }

    private GradientDrawable plate(int fill, int edge, float corner) {
        final GradientDrawable plate = new GradientDrawable();
        plate.setColor(fill);
        plate.setStroke(dp(1.5f), edge);
        plate.setCornerRadius(corner);
        return plate;
    }

    private TextView button(int size, OnClickListener does) {
        final TextView button = text(getContext(), size, kGold);
        button.setGravity(Gravity.CENTER);
        button.setMinHeight(dp(44));
        button.setPadding(dp(16), dp(8), dp(16), dp(8));
        button.setBackground(new RippleDrawable(ColorStateList.valueOf(0x66FFD673),
            plate(Color.rgb(40, 30, 19), kEdge, dp(10)), null));
        button.setFocusable(true);
        button.setOnClickListener(does);
        return button;
    }

    // A button of the row at the foot, after those before it.
    TextView addTool(OnClickListener does) {
        final TextView button = button(14, does);
        final LayoutParams place = new LayoutParams(LayoutParams.WRAP_CONTENT, LayoutParams.WRAP_CONTENT);
        place.setMarginEnd(dp(10));
        tools.addView(button, tools.getChildCount() - 1, place);
        return button;
    }

    // A button under the words.
    TextView addAction(int label, OnClickListener does) {
        final TextView button = button(16, does);
        button.setText(label);
        final LayoutParams place = new LayoutParams(LayoutParams.WRAP_CONTENT, LayoutParams.WRAP_CONTENT);
        place.setMargins(dp(6), 0, dp(6), 0);
        actions.addView(button, place);
        return button;
    }

    // The games, under a line of words.
    void games(String text) {
        note.setText(text);
        cards.setVisibility(VISIBLE);
        work.setVisibility(GONE);
        tools.setVisibility(VISIBLE);
    }

    // Words in the games' place, over the actions left showing.
    void words(String text) {
        note.setText("");
        words.setText(text);
        bar.setVisibility(GONE);
        actions.setVisibility(VISIBLE);
        cards.setVisibility(GONE);
        work.setVisibility(VISIBLE);
        tools.setVisibility(VISIBLE);
    }

    // How far some work is, in thousandths, with nothing to press.
    void progress(String text, int permille) {
        words(text);
        bar.setProgress(permille);
        bar.setVisibility(VISIBLE);
        actions.setVisibility(GONE);
        tools.setVisibility(GONE);
    }
}
