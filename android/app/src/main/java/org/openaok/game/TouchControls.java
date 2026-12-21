package org.openaok.game;

import android.app.AlertDialog;
import android.content.Context;
import android.content.SharedPreferences;
import android.content.res.ColorStateList;
import android.graphics.BitmapFactory;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.os.Handler;
import android.os.Looper;
import android.view.DisplayCutout;
import android.view.HapticFeedbackConstants;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowInsets;
import android.widget.FrameLayout;
import android.widget.ImageButton;
import android.widget.ImageView;

import org.libsdl.app.SDLActivity;

import java.io.IOException;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/**
 * Buttons laid over the match for what a phone has no keys for. Each presses
 * the engine's own hotkey, so what it does, and whether it may, is the
 * engine's to say; the simulation sees the same commands a keyboard gives.
 *
 * They are there only while the map takes input: the engine says so
 * (src/hal/Touch), and over a menu, a dialog or a movie they are gone. Two
 * stay on once tapped: the order button, under which a tap on the map sends
 * the selected units there without the wait of a held finger, and Shift, which
 * adds to a selection and queues orders. The player chooses the rest, the side
 * and the look from the pencil's dialog.
 */
final class TouchControls extends FrameLayout {
    private static native int nativeState();
    private static native void nativeOrders(boolean on);
    private static native void nativeCoveredLeft(int pixels);

    // nativeState's bits.
    private static final int kInMatch = 1;
    private static final int kAiming = 2;

    private static final int kPollMs = 120;
    private static final int kMaxGroups = 9;
    // Parts of the screen's height the game's own bar and panel take.
    private static final float kTopBar = 0.05f;
    // Galactic Battlegrounds' panel is taller, its readouts on its top edge.
    private static final float kPanel = BuildConfig.GALACTIC ? 0.35f : 0.285f;
    // A button's side, dp: what fits kRows of them in a column, within these.
    private static final int kRows = 5;
    private static final int kSmallest = 44;
    private static final int kLargest = 60;
    private static final int kGap = 4;

    private static final int kOrders = -1;
    private static final int kShift = -2;
    private static final int kEdit = -3;
    private static final int kCancel = -4;

    private static final class Action {
        final String id;      // its icon in the assets, and its name in the settings
        final int label;
        final int key;        // an Android key code, or one of the above
        final int group;      // 1-9 for a control group, otherwise 0
        final boolean right;  // the right thumb's column

        Action(String id, int label, int key, int group, boolean right) {
            this.id = id;
            this.label = label;
            this.key = key;
            this.group = group;
            this.right = right;
        }
    }

    private static final List<Action> kActions = new ArrayList<>();
    static {
        kActions.add(new Action("idle_villager", R.string.idle_villager, KeyEvent.KEYCODE_PERIOD, 0, false));
        kActions.add(new Action("idle_military", R.string.idle_military, KeyEvent.KEYCODE_COMMA, 0, false));
        kActions.add(new Action("town_center", R.string.town_center, KeyEvent.KEYCODE_H, 0, false));
        kActions.add(new Action("next_notification", R.string.next_notification, KeyEvent.KEYCODE_MOVE_HOME, 0, false));
        kActions.add(new Action("focus_selection", R.string.focus_selection, KeyEvent.KEYCODE_SPACE, 0, false));
        kActions.add(new Action("delete_unit", R.string.delete_unit, KeyEvent.KEYCODE_FORWARD_DEL, 0, false));
        kActions.add(new Action("context_order", R.string.context_order, kOrders, 0, true));
        kActions.add(new Action("selection_add", R.string.selection_add, kShift, 0, true));
        for (int i = 1; i <= kMaxGroups; ++i) {
            kActions.add(new Action("group_" + i, R.string.group, KeyEvent.KEYCODE_0 + i, i, true));
        }
    }
    private static final Set<String> kDefaults = new LinkedHashSet<>(Arrays.asList(
        "idle_villager", "idle_military", "town_center", "next_notification",
        "context_order", "selection_add", "group_1", "group_2", "group_3"));

    private final Handler handler = new Handler(Looper.getMainLooper());
    private final SharedPreferences settings;
    private final List<View> buttons = new ArrayList<>();
    private ImageButton cancel;
    private ImageButton orders;
    private ImageButton shift;
    private boolean ordersOn;
    private boolean shiftOn;
    private boolean running;
    private boolean editing;
    private int insetLeft;
    private int insetRight;
    private int coveredLeft;   // how far the left buttons reach in, pixels

    TouchControls(Context context) {
        super(context);
        settings = context.getSharedPreferences("touch_controls", Context.MODE_PRIVATE);
        setVisibility(GONE);
        setMotionEventSplittingEnabled(true);
        build();
    }

    // The activity comes to the front, or leaves it.
    void resume() {
        if (running) return;
        running = true;
        handler.post(poll);
    }

    void pause() {
        running = false;
        handler.removeCallbacks(poll);
        release();
    }

    private final Runnable poll = new Runnable() {
        @Override
        public void run() {
            if (!running) return;
            final int state;
            try {
                state = nativeState();
            } catch (UnsatisfiedLinkError e) {
                return;   // The engine's library did not load; SDLActivity says so itself.
            }
            nativeCoveredLeft(coveredLeft);
            final boolean match = (state & kInMatch) != 0 && !editing;
            if (!match && getVisibility() == VISIBLE) {
                // A latched Shift would follow the player into a menu.
                release();
                setVisibility(GONE);
            } else if (match && getVisibility() != VISIBLE) {
                setVisibility(VISIBLE);
            }
            final int aiming = (state & kAiming) != 0 ? VISIBLE : GONE;
            if (cancel.getVisibility() != aiming) cancel.setVisibility(aiming);
            handler.postDelayed(this, kPollMs);
        }
    };

    @Override
    public WindowInsets onApplyWindowInsets(WindowInsets insets) {
        final DisplayCutout cutout = insets.getDisplayCutout();
        insetLeft = cutout == null ? 0 : cutout.getSafeInsetLeft();
        insetRight = cutout == null ? 0 : cutout.getSafeInsetRight();
        requestLayout();
        return super.onApplyWindowInsets(insets);
    }

    private int dp(float value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    // A touch between the buttons is the map's.
    @Override
    public boolean onTouchEvent(MotionEvent event) {
        return false;
    }

    private void build() {
        removeAllViews();
        buttons.clear();
        orders = null;
        shift = null;
        final Set<String> shown = settings.getStringSet("shown", kDefaults);
        for (Action action : kActions) {
            if (shown.contains(action.id)) buttons.add(add(action));
        }
        buttons.add(add(new Action("control_editor", R.string.control_editor, kEdit, 0, false)));
        cancel = add(new Action("cancel", R.string.cancel_order, kCancel, 0, true));
        cancel.setVisibility(GONE);
        mark();
        requestLayout();
    }

    private String name(Action action) {
        return action.group > 0 ? getResources().getString(action.label, action.group)
                                : getResources().getString(action.label);
    }

    private ImageButton add(Action action) {
        final ImageButton button = new ImageButton(getContext());
        button.setTag(action);
        button.setContentDescription(name(action));
        button.setScaleType(ImageView.ScaleType.FIT_CENTER);
        // The keys a real keyboard sends go to the game, not round the buttons.
        button.setFocusable(false);
        final String folder = contrast() ? "controls/high_contrast/" : "controls/normal/";
        try (InputStream in = getContext().getAssets().open(folder + action.id + ".png")) {
            button.setImageBitmap(BitmapFactory.decodeStream(in));
        } catch (IOException e) {
            throw new IllegalStateException("no icon for " + action.id, e);
        }
        button.setOnClickListener(v -> act(action));
        if (action.group > 0) {
            button.setOnLongClickListener(v -> {
                // Ctrl and the digit: the selection becomes the group.
                release();
                SDLActivity.onNativeKeyDown(KeyEvent.KEYCODE_CTRL_LEFT);
                tap(action.key);
                SDLActivity.onNativeKeyUp(KeyEvent.KEYCODE_CTRL_LEFT);
                return true;
            });
        }
        if (action.key == kOrders) orders = button;
        if (action.key == kShift) shift = button;
        dress(button, false);
        addView(button);
        return button;
    }

    private void dress(ImageButton button, boolean on) {
        final GradientDrawable plate = new GradientDrawable();
        plate.setColor(Color.parseColor(on ? "#E08A5A1E" : contrast() ? "#F0100C08" : "#A833281F"));
        plate.setStroke(dp(on ? 2 : 1), Color.parseColor(on || contrast() ? "#FFD673" : "#B69A62"));
        plate.setCornerRadius(dp(8));
        button.setBackground(new RippleDrawable(ColorStateList.valueOf(0x66FFD673), plate, null));
        button.setSelected(on);
    }

    private static void tap(int key) {
        SDLActivity.onNativeKeyDown(key);
        SDLActivity.onNativeKeyUp(key);
    }

    private void act(Action action) {
        performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);
        switch (action.key) {
        case kOrders:
            ordersOn = !ordersOn;
            nativeOrders(ordersOn);
            mark();
            break;
        case kShift:
            if (shiftOn) {
                release();
            } else {
                shiftOn = true;
                SDLActivity.onNativeKeyDown(KeyEvent.KEYCODE_SHIFT_LEFT);
                mark();
            }
            break;
        case kEdit:
            edit();
            break;
        case kCancel:
            tap(KeyEvent.KEYCODE_ESCAPE);
            break;
        default:
            tap(action.key);
            break;
        }
    }

    // Lets go of Shift. The order button stays as it is: it only ever acts on
    // the map.
    private void release() {
        if (!shiftOn) return;
        shiftOn = false;
        SDLActivity.onNativeKeyUp(KeyEvent.KEYCODE_SHIFT_LEFT);
        mark();
    }

    private void mark() {
        if (orders == null && ordersOn) {
            // Its button was taken off while on.
            ordersOn = false;
            nativeOrders(false);
        }
        if (orders != null) dress(orders, ordersOn);
        if (shift != null) dress(shift, shiftOn);
    }

    private boolean contrast() {
        return settings.getBoolean("contrast", false);
    }

    private boolean mirrored() {
        return settings.getBoolean("mirrored", false);
    }

    // Which buttons there are, the side they are on and how they look. The
    // system pauses the game while the dialog has the focus.
    private void edit() {
        release();
        final int extra = 2;
        final String[] names = new String[kActions.size() + extra];
        final boolean[] on = new boolean[names.length];
        final Set<String> shown = settings.getStringSet("shown", kDefaults);
        names[0] = getResources().getString(R.string.left_handed);
        on[0] = mirrored();
        names[1] = getResources().getString(R.string.high_contrast);
        on[1] = contrast();
        for (int i = 0; i < kActions.size(); ++i) {
            names[i + extra] = name(kActions.get(i));
            on[i + extra] = shown.contains(kActions.get(i).id);
        }
        editing = true;
        new AlertDialog.Builder(getContext(), android.R.style.Theme_DeviceDefault_Dialog_Alert)
            .setTitle(R.string.control_editor)
            .setMultiChoiceItems(names, on, (dialog, which, checked) -> on[which] = checked)
            .setPositiveButton(android.R.string.ok, (dialog, which) -> {
                final Set<String> chosen = new LinkedHashSet<>();
                for (int i = 0; i < kActions.size(); ++i) {
                    if (on[i + extra]) chosen.add(kActions.get(i).id);
                }
                settings.edit().putBoolean("mirrored", on[0]).putBoolean("contrast", on[1])
                    .putStringSet("shown", chosen).apply();
                build();
            })
            .setNeutralButton(R.string.reset, (dialog, which) -> {
                settings.edit().clear().apply();
                build();
            })
            .setNegativeButton(android.R.string.cancel, null)
            .setOnDismissListener(dialog -> editing = false)
            .show();
    }

    // Two columns, one for each thumb, between the game's top bar and its
    // panel; one too long for the space goes on in another beside it, toward
    // the middle.
    @Override
    protected void onLayout(boolean changed, int l, int t, int r, int b) {
        final int width = r - l, height = b - t;
        final int size = side(height), gap = dp(kGap), margin = dp(8);
        final int top = top(height), bottom = bottom(height);
        final int rows = Math.max(1, (bottom - top + gap) / (size + gap));
        int left = 0, right = 0;
        coveredLeft = 0;
        for (View button : buttons) {
            final boolean onRight = ((Action) button.getTag()).right != mirrored();
            final int at = onRight ? right++ : left++;
            final int y = top + (at % rows) * (size + gap);
            final int in = margin + (at / rows) * (size + gap);
            final int x = onRight ? width - insetRight - in - size : insetLeft + in;
            button.layout(x, y, x + size, y + size);
            if (!onRight) coveredLeft = Math.max(coveredLeft, x + size);
        }
        // Alone, over the middle of the panel's edge, while there is something
        // to call off.
        final int x = (width - size) / 2;
        cancel.layout(x, bottom - size, x + size, bottom);
    }

    private int top(int height) {
        return Math.round(height * kTopBar) + dp(kGap);
    }

    private int bottom(int height) {
        return Math.round(height * (1 - kPanel)) - dp(kGap);
    }

    private int side(int height) {
        final int fits = (bottom(height) - top(height) - (kRows - 1) * dp(kGap)) / kRows;
        return Math.max(dp(kSmallest), Math.min(dp(kLargest), fits));
    }

    @Override
    protected void onMeasure(int widthSpec, int heightSpec) {
        final int exact = MeasureSpec.makeMeasureSpec(side(MeasureSpec.getSize(heightSpec)), MeasureSpec.EXACTLY);
        for (int i = 0; i < getChildCount(); ++i) {
            final View child = getChildAt(i);
            child.setPadding(dp(7), dp(7), dp(7), dp(7));
            child.measure(exact, exact);
        }
        setMeasuredDimension(MeasureSpec.getSize(widthSpec), MeasureSpec.getSize(heightSpec));
    }
}
