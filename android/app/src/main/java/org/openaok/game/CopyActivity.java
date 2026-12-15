package org.openaok.game;

import android.app.Activity;
import android.content.Intent;
import android.database.Cursor;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.provider.DocumentsContract;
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
import java.io.FileWriter;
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
import java.util.Map;
import java.util.zip.CRC32;

/**
 * The launcher. The engine reads the game's data from files beside its build
 * directory, and the APK holds none of it: the player makes a folder of it on
 * a computer from their own CD (android/package.py) and copies it to the
 * phone. On first start this asks for that folder and copies it into the app's
 * own storage, checking every file against the folder's manifest.txt (its
 * CRC-32, size and path), then starts the game. Data of another version than
 * this build plays from (BuildConfig.DATA_VERSION, the folder's version.txt)
 * is asked for again. A folder chosen replaces the whole of the copy before
 * it, so one made without sound or movies frees the space they took.
 *
 * A folder put in the app's own place on the shared storage
 * (Android/data/<app>/files/OpenAoK-data, where adb can write) is installed
 * without asking, and removed once it is.
 */
public class CopyActivity extends Activity {
    private static final int kChooseFolder = 1;
    // The name android/package.py gives the folder, looked for inside the one
    // chosen if that is not it.
    private static final String kFolderName = "OpenAoK-data";
    // Room left free beside the data.
    private static final long kSpare = 64L << 20;

    private LinearLayout layout;
    private TextView status;
    private ProgressBar bar;
    private Button choose;
    private Button play;

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        final int installed = installedVersion();
        if (installed == BuildConfig.DATA_VERSION) {
            play();
            return;
        }
        build();
        final File external = getExternalFilesDir(null);
        final File waiting = external == null ? null : new File(external, kFolderName);
        if (waiting != null && new File(waiting, "manifest.txt").isFile()) {
            start(() -> {
                install(new PlainFolder(waiting));
                remove(waiting);
            });
        } else {
            show(getString(installed > 0 ? R.string.data_outdated : R.string.data_needed), installed > 0);
        }
    }

    private File game() {
        return new File(getFilesDir(), "game");
    }

    private File marker() {
        return new File(game(), ".installed");
    }

    // The version of the data copied in, or 0 when there is none.
    private int installedVersion() {
        try {
            return Integer.parseInt(new String(Files.readAllBytes(marker().toPath()), StandardCharsets.UTF_8).trim());
        } catch (IOException | NumberFormatException e) {
            return 0;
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
        choose = new Button(this);
        choose.setText(R.string.choose_folder);
        choose.setOnClickListener(v -> {
            Intent pick = new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);
            startActivityForResult(pick, kChooseFolder);
        });
        play = new Button(this);
        play.setText(R.string.play_anyway);
        play.setOnClickListener(v -> play());
        layout.addView(status);
        layout.addView(bar, new LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT));
        LinearLayout buttons = new LinearLayout(this);
        buttons.setGravity(Gravity.CENTER);
        buttons.addView(choose);
        buttons.addView(play);
        layout.addView(buttons);
        setContentView(layout);
        layout.setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
    }

    // The words, and the buttons beneath them; `playable` offers to play with
    // the data already copied in.
    private void show(String text, boolean playable) {
        status.setText(text);
        bar.setVisibility(View.GONE);
        choose.setVisibility(View.VISIBLE);
        play.setVisibility(playable ? View.VISIBLE : View.GONE);
    }

    @Override
    protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (request != kChooseFolder || result != RESULT_OK || data == null || data.getData() == null) return;
        final Uri tree = data.getData();
        start(() -> install(new ChosenFolder(tree)));
    }

    private interface Work {
        void run() throws IOException;
    }

    // Installs on a thread of its own, then plays, or says what went wrong.
    private void start(Work work) {
        choose.setVisibility(View.GONE);
        play.setVisibility(View.GONE);
        bar.setVisibility(View.VISIBLE);
        bar.setProgress(0);
        status.setText(R.string.reading);
        new Thread(() -> {
            try {
                work.run();
                runOnUiThread(this::play);
            } catch (IOException | RuntimeException e) {
                Log.e("OpenAoK", "installing the game data", e);
                final boolean playable = installedVersion() > 0;
                final String why = e instanceof Problem ? e.getMessage() : getString(R.string.unreadable);
                runOnUiThread(() -> show(why, playable));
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
            final Entry inside = top.get(kFolderName);
            if (!top.containsKey("manifest.txt") && inside != null && inside.folder) root = inside.id;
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

    private void install(Source source) throws IOException {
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

        // CRC-32, size, path.
        List<String[]> wanted = new ArrayList<>();
        long total = 0;
        for (String line : lines(source, "manifest.txt")) {
            String[] parts = line.split(" ", 3);
            if (parts.length != 3) continue;
            // Nothing is read or written outside the two folders, and the copy
            // now in place is not given up for one with files missing.
            if (parts[2].startsWith("/") || Arrays.asList(parts[2].split("/")).contains("..")) {
                throw new Problem(getString(R.string.not_data));
            }
            if (!source.has(parts[2])) throw new Problem(getString(R.string.missing_file, parts[2]));
            wanted.add(parts);
            total += Long.parseLong(parts[1]);
        }

        File game = game();
        marker().delete();
        // The old copy, all but the folder the game runs in.
        File[] old = game.listFiles();
        if (old != null) {
            for (File item : old) {
                if (!item.getName().equals("build")) remove(item);
            }
        }
        new File(game, "build").mkdirs();
        if (game.getUsableSpace() < total + kSpare) {
            throw new Problem(getString(R.string.no_space, (total + kSpare) >> 20));
        }
        byte[] buffer = new byte[1 << 20];
        long done = 0;
        int shown = -1;
        for (String[] item : wanted) {
            File out = new File(game, item[2]);
            File parent = out.getParentFile();
            if (parent != null) parent.mkdirs();
            CRC32 crc = new CRC32();
            long size = 0;
            try (InputStream in = source.open(item[2]); OutputStream os = new FileOutputStream(out)) {
                int n;
                while ((n = in.read(buffer)) > 0) {
                    os.write(buffer, 0, n);
                    crc.update(buffer, 0, n);
                    size += n;
                    done += n;
                    final int permille = total > 0 ? (int) (done * 1000 / total) : 1000;
                    if (permille != shown) {
                        shown = permille;
                        final long mb = done >> 20, all = total >> 20;
                        runOnUiThread(() -> {
                            bar.setProgress(permille);
                            status.setText(getString(R.string.copying, mb, all));
                        });
                    }
                }
            }
            if (size != Long.parseLong(item[1]) || crc.getValue() != Long.parseLong(item[0], 16)) {
                throw new Problem(getString(R.string.damaged_file, item[2]));
            }
        }
        try (FileWriter w = new FileWriter(marker())) {
            w.write(Integer.toString(BuildConfig.DATA_VERSION));
        }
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
        startActivity(new Intent(this, GameActivity.class));
        finish();
    }
}
