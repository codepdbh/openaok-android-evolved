package org.openaok.game;

import android.Manifest;
import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.SharedPreferences;
import android.database.Cursor;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.DocumentsContract;
import android.provider.Settings;
import android.util.Log;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.TextView;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.zip.CRC32;

/**
 * The launcher. The engine reads the game's data from files beside its build
 * directory, and the APK holds none of it: the player makes a folder of it on
 * a computer from their own CD (android/package.py) and copies what it holds
 * into aokandroidevolved on the phone's storage (DataFolder), where the game
 * plays from it. The first time a folder is found there, every file is checked
 * against its manifest.txt (its CRC-32, size and path); after that only the
 * sizes are. Data of another version than this build plays from
 * (BuildConfig.DATA_VERSION, the folder's version.txt) is asked for again.
 *
 * Reading that folder takes the player's leave to reach all files, asked for
 * here. A copy the app already had in its own storage is moved there. A folder
 * chosen elsewhere is copied there, or, without that leave, into the app's own
 * storage; it replaces the whole of the data before it, so one made without
 * sound or movies frees the space they took.
 *
 * With the data of both The Age of Kings and The Conquerors there, the player
 * is asked which to play; with one of them, it starts.
 */
public class CopyActivity extends Activity {
    private static final int kChooseFolder = 1;
    private static final int kAskStorage = 2;
    // What the data is in, beside its manifest and version: all that a new
    // copy replaces.
    private static final String[] kParts = {"assets", "fonts", "original_game_1999"};
    // Room left free beside the data.
    private static final long kSpare = 64L << 20;

    private LinearLayout layout;
    private TextView status;
    private ProgressBar bar;
    private Button allow;
    private Button choose;
    private Button play;
    private Button kings;
    private Button conquerors;
    private boolean working;
    // The game being prepared or played (DataFolder).
    private String game = DataFolder.kKings;

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        build();
    }

    // Also on coming back from the settings, or from copying the folder.
    @Override
    protected void onResume() {
        super.onResume();
        if (!working) look();
    }

    private SharedPreferences settings() {
        return getSharedPreferences("data", MODE_PRIVATE);
    }

    private int ownVersion() {
        return DataFolder.version(DataFolder.ownMarker(this));
    }

    // Finds the data and plays, or asks for what is missing.
    private void look() {
        final boolean own = ownVersion() == BuildConfig.DATA_VERSION;
        if (!DataFolder.allowed(this)) {
            if (own && settings().getBoolean("own_copy", false)) {
                play();
                return;
            }
            show(getString(R.string.storage_needed, DataFolder.kName), true, own);
            return;
        }
        final boolean first = ready(DataFolder.kKings);
        final boolean second = ready(DataFolder.kConquerors);
        final File data = DataFolder.sharedData(this, DataFolder.kKings);
        final int version = data == null ? 0 : DataFolder.version(new File(data, "version.txt"));
        if (first && second) {
            offer();
        } else if (first || second) {
            begin(first ? DataFolder.kKings : DataFolder.kConquerors);
        } else if (own) {
            start(this::moveOwn);
        } else if (data != null) {
            show(getString(R.string.wrong_version, version, BuildConfig.DATA_VERSION), false, false);
        } else {
            DataFolder.shared().mkdirs();
            show(getString(R.string.data_needed, DataFolder.kName), false, false);
        }
    }

    // Whether a game's data is in the shared folder, of this build's version.
    private boolean ready(String which) {
        final File data = DataFolder.sharedData(this, which);
        return data != null && DataFolder.version(new File(data, "version.txt")) == BuildConfig.DATA_VERSION;
    }

    // Which game to play.
    private void offer() {
        show(getString(R.string.which_game), false, false);
        choose.setVisibility(View.GONE);
        kings.setVisibility(View.VISIBLE);
        conquerors.setVisibility(View.VISIBLE);
    }

    // Plays a game whose data is there, once that has been checked.
    private void begin(String which) {
        game = which;
        final File data = DataFolder.sharedData(this, which);
        if (checkedBefore(data)) play();
        else start(() -> check(data));
    }

    // Asks for leave to read the shared folder.
    private void ask() {
        if (Build.VERSION.SDK_INT < 30) {
            requestPermissions(new String[] {Manifest.permission.WRITE_EXTERNAL_STORAGE}, kAskStorage);
            return;
        }
        try {
            startActivity(new Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION,
                                     Uri.parse("package:" + getPackageName())));
        } catch (ActivityNotFoundException e) {
            startActivity(new Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION));
        }
    }

    private void build() {
        layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setGravity(Gravity.CENTER);
        layout.setBackgroundColor(Color.BLACK);
        layout.setPadding(96, 0, 96, 0);
        status = new TextView(this);
        status.setTextColor(Color.rgb(230, 200, 120));
        status.setTextSize(18);
        status.setGravity(Gravity.CENTER);
        bar = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        bar.setMax(1000);
        bar.setVisibility(View.GONE);
        allow = new Button(this);
        allow.setText(R.string.allow_storage);
        allow.setOnClickListener(v -> ask());
        choose = new Button(this);
        choose.setText(R.string.choose_folder);
        choose.setOnClickListener(v -> {
            Intent pick = new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);
            startActivityForResult(pick, kChooseFolder);
        });
        play = new Button(this);
        play.setText(R.string.play_anyway);
        play.setOnClickListener(v -> {
            settings().edit().putBoolean("own_copy", true).apply();
            play();
        });
        kings = new Button(this);
        kings.setText(R.string.game_kings);
        kings.setOnClickListener(v -> begin(DataFolder.kKings));
        conquerors = new Button(this);
        conquerors.setText(R.string.game_conquerors);
        conquerors.setOnClickListener(v -> begin(DataFolder.kConquerors));
        layout.addView(status);
        layout.addView(bar, new LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT));
        LinearLayout buttons = new LinearLayout(this);
        buttons.setGravity(Gravity.CENTER);
        buttons.addView(allow);
        buttons.addView(choose);
        buttons.addView(play);
        buttons.addView(kings);
        buttons.addView(conquerors);
        layout.addView(buttons);
        setContentView(layout);
        layout.setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
    }

    // The words, and the buttons beneath them; `ask` offers the way to the
    // shared folder, `playable` to play with the app's own copy.
    private void show(String text, boolean ask, boolean playable) {
        status.setText(text);
        bar.setVisibility(View.GONE);
        allow.setVisibility(ask ? View.VISIBLE : View.GONE);
        choose.setVisibility(playable ? View.GONE : View.VISIBLE);
        play.setVisibility(playable ? View.VISIBLE : View.GONE);
        kings.setVisibility(View.GONE);
        conquerors.setVisibility(View.GONE);
    }

    @Override
    protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (request != kChooseFolder || result != RESULT_OK || data == null || data.getData() == null) return;
        final Uri tree = data.getData();
        // The shared folder itself is played from as it is, not copied onto
        // itself.
        final String id = DocumentsContract.getTreeDocumentId(tree);
        if (DataFolder.allowed(this) && (id + "/").startsWith("primary:" + DataFolder.kName + "/")) return;
        start(() -> {
            final Source source = new ChosenFolder(tree);
            game = source.has("edition.txt") ? DataFolder.kConquerors : DataFolder.kKings;
            if (DataFolder.allowed(this)) {
                install(source, DataFolder.home(game));
                return;
            }
            // The app's own storage holds The Age of Kings alone.
            if (game.equals(DataFolder.kConquerors)) throw new Problem(getString(R.string.not_data));
            DataFolder.ownMarker(this).delete();
            install(source, DataFolder.own(this));
            write(DataFolder.ownMarker(this), Integer.toString(BuildConfig.DATA_VERSION));
        });
    }

    private interface Work {
        void run() throws IOException;
    }

    // Works on a thread of its own, then plays, or says what went wrong.
    private void start(Work work) {
        working = true;
        allow.setVisibility(View.GONE);
        choose.setVisibility(View.GONE);
        play.setVisibility(View.GONE);
        kings.setVisibility(View.GONE);
        conquerors.setVisibility(View.GONE);
        bar.setVisibility(View.VISIBLE);
        bar.setProgress(0);
        status.setText(R.string.reading);
        new Thread(() -> {
            try {
                work.run();
                runOnUiThread(this::play);
            } catch (IOException | RuntimeException e) {
                Log.e("OpenAoK", "preparing the game data", e);
                final String why = e instanceof Problem ? e.getMessage() : getString(R.string.unreadable);
                runOnUiThread(() -> {
                    working = false;
                    show(why, false, ownVersion() == BuildConfig.DATA_VERSION);
                });
            }
        }).start();
    }

    // What went wrong, in words for the player.
    private static final class Problem extends IOException {
        Problem(String message) {
            super(message);
        }
    }

    // A folder of the game's data, wherever it is.
    private interface Source {
        boolean has(String path);
        InputStream open(String path) throws IOException;
    }

    private static final class PlainFolder implements Source {
        private final File root;

        PlainFolder(File root) {
            this.root = root;
        }

        @Override public boolean has(String path) { return new File(root, path).isFile(); }
        @Override public InputStream open(String path) throws IOException {
            return new FileInputStream(new File(root, path));
        }
    }

    // The folder the player chose, or the one package.py made inside it.
    private final class ChosenFolder implements Source {
        private final Uri tree;
        private final Map<String, String> files = new HashMap<>();

        ChosenFolder(Uri tree) throws IOException {
            this.tree = tree;
            String root = DocumentsContract.getTreeDocumentId(tree);
            final Map<String, Entry> top = children(tree, root);
            if (!top.containsKey("manifest.txt")) {
                for (String made : new String[] {DataFolder.kPackage, DataFolder.kConquerorsPackage}) {
                    final Entry inside = top.get(made);
                    if (inside == null || !inside.folder) continue;
                    root = inside.id;
                    break;
                }
            }
            walk(tree, root, "", files);
        }

        @Override public boolean has(String path) { return files.containsKey(path); }
        @Override public InputStream open(String path) throws IOException {
            return CopyActivity.this.open(tree, files.get(path));
        }
    }

    // A document in the chosen tree: its id, and whether it is a folder.
    private static final class Entry {
        final String id;
        final boolean folder;

        Entry(String id, boolean folder) {
            this.id = id;
            this.folder = folder;
        }
    }

    private Map<String, Entry> children(Uri tree, String folder) throws IOException {
        Map<String, Entry> out = new HashMap<>();
        Uri uri = DocumentsContract.buildChildDocumentsUriUsingTree(tree, folder);
        String[] columns = {DocumentsContract.Document.COLUMN_DOCUMENT_ID,
                            DocumentsContract.Document.COLUMN_DISPLAY_NAME,
                            DocumentsContract.Document.COLUMN_MIME_TYPE};
        try (Cursor c = getContentResolver().query(uri, columns, null, null, null)) {
            if (c == null) throw new IOException("Could not read the folder.");
            while (c.moveToNext()) {
                out.put(c.getString(1), new Entry(c.getString(0),
                    DocumentsContract.Document.MIME_TYPE_DIR.equals(c.getString(2))));
            }
        }
        return out;
    }

    // Every file under `folder`, by its path from it.
    private void walk(Uri tree, String folder, String prefix, Map<String, String> files) throws IOException {
        for (Map.Entry<String, Entry> child : children(tree, folder).entrySet()) {
            String path = prefix + child.getKey();
            if (child.getValue().folder) {
                walk(tree, child.getValue().id, path + "/", files);
            } else {
                files.put(path, child.getValue().id);
            }
        }
    }

    private InputStream open(Uri tree, String id) throws IOException {
        InputStream in = getContentResolver().openInputStream(DocumentsContract.buildDocumentUriUsingTree(tree, id));
        if (in == null) throw new IOException("Could not open a file in the folder.");
        return in;
    }

    private static List<String> lines(Source source, String path) throws IOException {
        List<String> out = new ArrayList<>();
        try (BufferedReader reader = new BufferedReader(new InputStreamReader(source.open(path), StandardCharsets.UTF_8))) {
            String line;
            while ((line = reader.readLine()) != null) out.add(line);
        }
        return out;
    }

    // A line of the manifest.
    private static final class Item {
        final long crc;
        final long size;
        final String path;

        Item(long crc, long size, String path) {
            this.crc = crc;
            this.size = size;
            this.path = path;
        }

        @Override public String toString() {
            return String.format(Locale.ROOT, "%08x %d %s", crc, size, path);
        }
    }

    private List<Item> manifest(Source source) throws IOException {
        List<Item> out = new ArrayList<>();
        for (String line : lines(source, "manifest.txt")) {
            String[] parts = line.split(" ", 3);
            if (parts.length != 3) continue;
            // Nothing is read or written outside the data's folder.
            if (parts[2].startsWith("/") || Arrays.asList(parts[2].split("/")).contains("..")) {
                throw new Problem(getString(R.string.not_data));
            }
            out.add(new Item(Long.parseLong(parts[0], 16), Long.parseLong(parts[1]), parts[2]));
        }
        if (out.isEmpty()) throw new Problem(getString(R.string.not_data));
        return out;
    }

    // Shows how far through the data the work is.
    private final class Progress {
        private final int words;
        private final long total;
        private long done;
        private int shown = -1;

        Progress(int words, long total) {
            this.words = words;
            this.total = total;
        }

        void add(long bytes) {
            done += bytes;
            final int permille = total > 0 ? (int) (done * 1000 / total) : 1000;
            if (permille == shown) return;
            shown = permille;
            final long mb = done >> 20, all = total >> 20;
            runOnUiThread(() -> {
                bar.setProgress(permille);
                status.setText(getString(words, mb, all));
            });
        }
    }

    // Reads a file to its end, into `out` unless null; its CRC-32 and size.
    private static Item pass(InputStream in, OutputStream out, String path, byte[] buffer, Progress progress)
            throws IOException {
        CRC32 crc = new CRC32();
        long size = 0;
        int n;
        while ((n = in.read(buffer)) > 0) {
            if (out != null) out.write(buffer, 0, n);
            crc.update(buffer, 0, n);
            size += n;
            progress.add(n);
        }
        return new Item(crc.getValue(), size, path);
    }

    private static long total(List<Item> items) {
        long total = 0;
        for (Item item : items) total += item.size;
        return total;
    }

    // What names the data once it is checked: its place and its manifest.
    private static String stamp(File data) throws IOException {
        CRC32 crc = new CRC32();
        crc.update(Files.readAllBytes(new File(data, "manifest.txt").toPath()));
        return data.getPath() + " " + crc.getValue();
    }

    // Whether this data was checked whole before, and every file still has
    // its size.
    private boolean checkedBefore(File data) {
        try {
            if (!stamp(data).equals(settings().getString("checked_" + game, ""))) return false;
            for (Item item : manifest(new PlainFolder(data))) {
                if (new File(data, item.path).length() != item.size) return false;
            }
            return true;
        } catch (IOException | RuntimeException e) {
            return false;
        }
    }

    // Reads the whole of the data, file by file, against its manifest.
    private void check(File data) throws IOException {
        Source source = new PlainFolder(data);
        List<Item> items = manifest(source);
        Progress progress = new Progress(R.string.checking, total(items));
        byte[] buffer = new byte[1 << 20];
        for (Item item : items) {
            if (!source.has(item.path)) throw new Problem(getString(R.string.missing_file, item.path));
            try (InputStream in = source.open(item.path)) {
                Item read = pass(in, null, item.path, buffer, progress);
                if (read.size != item.size || read.crc != item.crc) {
                    throw new Problem(getString(R.string.damaged_file, item.path));
                }
            }
        }
        // Keeps the gallery and the music players out of the game's files.
        new File(data, ".nomedia").createNewFile();
        settings().edit().putString("checked_" + game, stamp(data)).apply();
    }

    // Puts the data of `source` in `target`, in place of any there.
    private void install(Source source, File target) throws IOException {
        if (!source.has("manifest.txt") || !source.has("version.txt")) {
            throw new Problem(getString(R.string.not_data));
        }
        int version;
        try {
            version = Integer.parseInt(lines(source, "version.txt").get(0).trim());
        } catch (RuntimeException e) {
            version = 0;
        }
        if (version != BuildConfig.DATA_VERSION) {
            throw new Problem(getString(R.string.wrong_version, version, BuildConfig.DATA_VERSION));
        }
        List<Item> items = manifest(source);
        // The copy now in place is not given up for one with files missing.
        for (Item item : items) {
            if (!source.has(item.path)) throw new Problem(getString(R.string.missing_file, item.path));
        }
        List<Item> copied = copy(source, items, target);
        for (int i = 0; i < items.size(); ++i) {
            if (copied.get(i).size != items.get(i).size || copied.get(i).crc != items.get(i).crc) {
                throw new Problem(getString(R.string.damaged_file, items.get(i).path));
            }
        }
        finish(target, items);
    }

    // The files named, copied, as they were read; `target` then has no
    // manifest, so it is not taken for data until finish().
    private List<Item> copy(Source source, List<Item> items, File target) throws IOException {
        new File(target, "manifest.txt").delete();
        for (String part : kParts) remove(new File(target, part));
        new File(target, "build").mkdirs();
        final long total = total(items);
        if (target.getUsableSpace() < total + kSpare) {
            throw new Problem(getString(R.string.no_space, (total + kSpare) >> 20));
        }
        new File(target, ".nomedia").createNewFile();
        Progress progress = new Progress(R.string.copying, total);
        byte[] buffer = new byte[1 << 20];
        List<Item> out = new ArrayList<>();
        for (Item item : items) {
            File file = new File(target, item.path);
            File parent = file.getParentFile();
            if (parent != null) parent.mkdirs();
            try (InputStream in = source.open(item.path); OutputStream os = new FileOutputStream(file)) {
                out.add(pass(in, os, item.path, buffer, progress));
            }
        }
        return out;
    }

    private void finish(File target, List<Item> items) throws IOException {
        StringBuilder text = new StringBuilder();
        for (Item item : items) text.append(item).append('\n');
        write(new File(target, "version.txt"), BuildConfig.DATA_VERSION + "\n");
        write(new File(target, "manifest.txt"), text.toString());
        settings().edit().putString("checked_" + game, stamp(target)).apply();
    }

    // The copy in the app's own storage, moved to the shared folder: removed
    // only once what was written there reads back the same.
    private void moveOwn() throws IOException {
        final File own = DataFolder.own(this);
        final File shared = DataFolder.shared();
        List<Item> items = new ArrayList<>();
        for (String part : kParts) list(new File(own, part), part, items);
        List<Item> copied = copy(new PlainFolder(own), items, shared);
        finish(shared, copied);
        check(shared);
        DataFolder.ownMarker(this).delete();
        remove(own);
    }

    // Every file under `folder`, by its path and size.
    private static void list(File folder, String path, List<Item> out) {
        File[] inside = folder.listFiles();
        if (inside == null) return;
        for (File file : inside) {
            String name = path + "/" + file.getName();
            if (file.isDirectory()) list(file, name, out);
            else out.add(new Item(0, file.length(), name));
        }
    }

    private static void write(File file, String text) throws IOException {
        Files.write(file.toPath(), text.getBytes(StandardCharsets.UTF_8));
    }

    // A file, or a folder and all it holds.
    private static void remove(File file) {
        File[] inside = file.listFiles();
        if (inside != null) {
            for (File item : inside) remove(item);
        }
        file.delete();
    }

    private void play() {
        startActivity(new Intent(this, GameActivity.class).putExtra(DataFolder.kGame, game));
        finish();
    }
}
