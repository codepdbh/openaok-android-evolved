package org.openaok.evolved.controls;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.view.WindowInsets;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.FrameLayout;
import android.widget.HorizontalScrollView;
import android.widget.ImageButton;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.Locale;

public final class ControlsActivity extends Activity {
    private static final String[] PROFILES = {"classic", "evolved", "tablet"};
    private static final String[] RATIOS = {"16x9", "16x10", "18x9", "19_5x9", "20x9", "foldable"};
    private static final String[] RATIO_LABELS = {"16:9", "16:10", "18:9", "19.5:9", "20:9", "Foldable"};
    private static final int JSON_LIMIT = 32 * 1024;
    private static final int IMPORT = 1;
    private static final int EXPORT = 2;

    private final ArrayList<String> catalog = new ArrayList<>();
    private final ArrayList<String> slots = new ArrayList<>();
    private boolean spanish;
    private int profile = 1;
    private int ratio;
    private boolean mirrored;
    private boolean contrast;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        spanish = Locale.getDefault().getLanguage().equals("es");
        try {
            JSONArray controls = assetJson("controls_manifest.json").getJSONArray("controls");
            for (int i = 0; i < controls.length(); i++) {
                catalog.add(controls.getJSONObject(i).getString("id"));
            }
            resetSlots();
            String previous = getPreferences(MODE_PRIVATE).getString("layout", "");
            if (!previous.isEmpty()) {
                try {
                    restore(new JSONObject(previous));
                } catch (JSONException | IOException invalid) {
                    message(label("Se restableció el perfil.", "The profile was reset."));
                }
            }
            render();
        } catch (JSONException | IOException failure) {
            TextView error = new TextView(this);
            error.setText(label("No se pudieron leer los recursos.", "Could not read control assets."));
            setContentView(error);
        }
    }

    private String label(String es, String en) {
        return spanish ? es : en;
    }

    private JSONObject assetJson(String path) throws IOException, JSONException {
        try (InputStream stream = getAssets().open(path)) {
            return new JSONObject(readJsonText(stream, 512 * 1024));
        }
    }

    private static String readJsonText(InputStream input, int limit) throws IOException {
        byte[] buffer = new byte[4096];
        ByteArrayOutputStream result = new ByteArrayOutputStream();
        int count;
        while ((count = input.read(buffer)) != -1) {
            if (count > limit - result.size()) throw new IOException("JSON size limit");
            result.write(buffer, 0, count);
        }
        return new String(result.toByteArray(), StandardCharsets.UTF_8);
    }

    private JSONArray layout(int profileIndex, int ratioIndex) throws IOException, JSONException {
        return assetJson("layouts/" + PROFILES[profileIndex] + "_" + RATIOS[ratioIndex] + ".json")
                .getJSONArray("controls");
    }

    private void resetSlots() throws IOException, JSONException {
        JSONArray defaults = layout(profile, ratio);
        slots.clear();
        for (int i = 0; i < defaults.length(); i++) {
            slots.add(defaults.getJSONObject(i).getString("id"));
        }
    }

    private JSONObject selection() throws JSONException {
        return new JSONObject().put("version", 1).put("profile", PROFILES[profile])
                .put("ratio", RATIOS[ratio]).put("mirrored", mirrored).put("contrast", contrast)
                .put("slots", new JSONArray(slots));
    }

    private int indexOf(String[] options, String value) throws JSONException {
        for (int i = 0; i < options.length; i++) {
            if (options[i].equals(value)) return i;
        }
        throw new JSONException("Unknown layout option");
    }

    private void restore(JSONObject configuration) throws JSONException, IOException {
        if (configuration.getInt("version") != 1) throw new JSONException("Unknown layout version");
        int newProfile = indexOf(PROFILES, configuration.getString("profile"));
        int newRatio = indexOf(RATIOS, configuration.getString("ratio"));
        boolean newMirror = configuration.getBoolean("mirrored");
        boolean newContrast = configuration.getBoolean("contrast");
        JSONArray requested = configuration.getJSONArray("slots");
        if (requested.length() != layout(newProfile, newRatio).length()) {
            throw new JSONException("Unexpected slot count");
        }
        LinkedHashSet<String> checked = new LinkedHashSet<>();
        for (int i = 0; i < requested.length(); i++) {
            String id = requested.getString(i);
            if (!catalog.contains(id) || !checked.add(id)) throw new JSONException("Invalid control");
        }
        profile = newProfile;
        ratio = newRatio;
        mirrored = newMirror;
        contrast = newContrast;
        slots.clear();
        slots.addAll(checked);
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    private GradientDrawable plate(String fill, String stroke, int radius) {
        GradientDrawable drawable = new GradientDrawable();
        drawable.setColor(Color.parseColor(fill));
        drawable.setStroke(dp(1), Color.parseColor(stroke));
        drawable.setCornerRadius(dp(radius));
        return drawable;
    }

    private void button(LinearLayout bar, String text, View.OnClickListener action) {
        Button button = new Button(this);
        button.setText(text);
        button.setAllCaps(false);
        button.setMinHeight(dp(48));
        button.setOnClickListener(action);
        bar.addView(button);
    }

    private void changed() {
        try {
            getPreferences(MODE_PRIVATE).edit().putString("layout", selection().toString()).apply();
            render();
        } catch (JSONException | IOException error) {
            message(label("No se pudo actualizar el perfil.", "Could not update the profile."));
        }
    }

    private void chooseSlot(int slot) {
        String[] names = catalog.stream().map(id -> id.replace('_', ' ')).toArray(String[]::new);
        new AlertDialog.Builder(this)
                .setTitle(label("Asignar acceso", "Assign a shortcut"))
                .setSingleChoiceItems(names, catalog.indexOf(slots.get(slot)), (dialog, index) -> {
                    String action = catalog.get(index);
                    int other = slots.indexOf(action);
                    String previous = slots.set(slot, action);
                    if (other >= 0) slots.set(other, previous);
                    dialog.dismiss();
                    changed();
                })
                .setNegativeButton(android.R.string.cancel, null)
                .show();
    }

    private void render() throws IOException, JSONException {
        JSONObject layout = assetJson("layouts/" + PROFILES[profile] + "_" + RATIOS[ratio] + ".json");
        JSONArray canvas = layout.getJSONArray("canvas_dp");
        int width = canvas.getInt(0);
        int height = canvas.getInt(1);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(Color.parseColor("#252520"));
        root.setOnApplyWindowInsetsListener((view, insets) -> {
            android.graphics.Insets safe = insets.getInsetsIgnoringVisibility(
                    WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
            view.setPadding(safe.left + dp(12), safe.top + dp(8), safe.right + dp(12), safe.bottom + dp(8));
            return insets;
        });
        TextView heading = new TextView(this);
        heading.setText(label("Editor de controles RTS", "RTS controls editor"));
        heading.setTextSize(24);
        heading.setTextColor(Color.parseColor("#E7D6B2"));
        root.addView(heading);

        HorizontalScrollView toolbar = new HorizontalScrollView(this);
        LinearLayout bar = new LinearLayout(this);
        toolbar.addView(bar);
        root.addView(toolbar);
        String[] profiles = {label("Clásico", "Classic"), "Evolved", label("Tableta", "Tablet")};
        button(bar, profiles[profile], view -> new AlertDialog.Builder(this)
                .setTitle(label("Perfil", "Profile"))
                .setSingleChoiceItems(profiles, profile, (dialog, which) -> {
                    dialog.dismiss();
                    if (which != profile) {
                        profile = which;
                        reset();
                    }
                }).show());
        button(bar, RATIO_LABELS[ratio], view -> new AlertDialog.Builder(this)
                .setTitle(label("Relación de aspecto", "Aspect ratio"))
                .setSingleChoiceItems(RATIO_LABELS, ratio, (dialog, which) -> {
                    dialog.dismiss();
                    ratio = which;
                    changed();
                }).show());
        checkBox(bar, label("Zurdo", "Left-handed"), mirrored, checked -> {
            mirrored = checked;
            changed();
        });
        checkBox(bar, label("Contraste alto", "High contrast"), contrast, checked -> {
            contrast = checked;
            changed();
        });
        button(bar, label("Importar", "Import"), view -> launchDocument(false));
        button(bar, label("Exportar", "Export"), view -> launchDocument(true));
        button(bar, label("Restablecer", "Reset"), view -> reset());

        TextView hint = new TextView(this);
        hint.setText(label("Toca un acceso para reasignarlo. Desplaza el tablero para ver todos los controles.",
                "Tap a shortcut to reassign it. Scroll the board to see every control."));
        hint.setPadding(0, dp(4), 0, dp(8));
        root.addView(hint);
        ScrollView vertical = new ScrollView(this);
        HorizontalScrollView horizontal = new HorizontalScrollView(this);
        FrameLayout board = new FrameLayout(this);
        board.setBackground(plate("#354432", "#B69A62", 10));
        horizontal.addView(board, new FrameLayout.LayoutParams(dp(width), dp(height)));
        vertical.addView(horizontal, new FrameLayout.LayoutParams(-1, -2));
        root.addView(vertical, new LinearLayout.LayoutParams(-1, 0, 1));
        JSONArray points = layout.getJSONArray("controls");
        for (int i = 0; i < slots.size(); i++) {
            String id = slots.get(i);
            JSONArray rect = points.getJSONObject(i).getJSONArray("rect");
            int size = rect.getInt(2);
            int x = rect.getInt(0);
            FrameLayout.LayoutParams position = new FrameLayout.LayoutParams(dp(size), dp(rect.getInt(3)));
            position.leftMargin = dp(mirrored ? width - x - size : x);
            position.topMargin = dp(rect.getInt(1));
            ImageButton shortcut = new ImageButton(this);
            shortcut.setContentDescription(id.replace('_', ' '));
            shortcut.setTooltipText(shortcut.getContentDescription());
            shortcut.setBackground(plate("#33281F", contrast ? "#FFD673" : "#B69A62", 7));
            shortcut.setPadding(dp(7), dp(7), dp(7), dp(7));
            shortcut.setScaleType(ImageView.ScaleType.FIT_CENTER);
            String prefix = contrast ? "png/variants/high_contrast/normal/" : "png/128/";
            try (InputStream stream = getAssets().open(prefix + id + ".png")) {
                Bitmap icon = BitmapFactory.decodeStream(stream);
                shortcut.setImageBitmap(icon);
            }
            int slot = i;
            shortcut.setOnClickListener(view -> chooseSlot(slot));
            board.addView(shortcut, position);
        }
        setContentView(root);
        root.requestApplyInsets();
    }

    private void checkBox(LinearLayout bar, String text, boolean checked,
                          java.util.function.Consumer<Boolean> action) {
        CheckBox box = new CheckBox(this);
        box.setText(text);
        box.setChecked(checked);
        box.setMinHeight(dp(48));
        box.setOnCheckedChangeListener((view, selected) -> action.accept(selected));
        bar.addView(box);
    }

    private void reset() {
        try {
            resetSlots();
            changed();
        } catch (IOException | JSONException error) {
            message(label("No se encontró el perfil.", "Could not find the profile."));
        }
    }

    private void launchDocument(boolean exporting) {
        Intent intent = new Intent(exporting ? Intent.ACTION_CREATE_DOCUMENT : Intent.ACTION_OPEN_DOCUMENT)
                .addCategory(Intent.CATEGORY_OPENABLE)
                .setType(exporting ? "application/json" : "*/*");
        if (exporting) intent.putExtra(Intent.EXTRA_TITLE, "evolved-controls.json");
        startActivityForResult(intent, exporting ? EXPORT : IMPORT);
    }

    @Override protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (result != RESULT_OK || data == null || data.getData() == null) return;
        Uri uri = data.getData();
        try {
            if (request == IMPORT) {
                try (InputStream input = getContentResolver().openInputStream(uri)) {
                    if (input == null) throw new IOException("Input unavailable");
                    restore(new JSONObject(readJsonText(input, JSON_LIMIT)));
                }
                changed();
            } else if (request == EXPORT) {
                try (OutputStream output = getContentResolver().openOutputStream(uri, "wt")) {
                    if (output == null) throw new IOException("Output unavailable");
                    output.write(selection().toString(2).getBytes(StandardCharsets.UTF_8));
                }
                message(label("Perfil exportado.", "Profile exported."));
            }
        } catch (IOException | JSONException error) {
            message(label("No se pudo transferir el perfil JSON.", "Could not transfer the JSON profile."));
        }
    }

    private void message(String text) {
        Toast.makeText(this, text, Toast.LENGTH_LONG).show();
    }
}
