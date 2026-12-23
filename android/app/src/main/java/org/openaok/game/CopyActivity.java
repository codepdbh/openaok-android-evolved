package org.openaok.game;

import android.Manifest;
import android.app.Activity;
import android.app.AlertDialog;
import android.app.ApplicationExitInfo;
import android.content.ActivityNotFoundException;
import android.content.ClipData;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.database.Cursor;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.DocumentsContract;
import android.provider.Settings;
import android.text.InputType;
import android.util.Log;
import android.view.View;
import android.view.WindowManager;
import android.view.inputmethod.EditorInfo;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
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
import java.text.DateFormat;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Date;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeSet;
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
 * Once a game's data is there the player is asked which to play, each shown with
 * the picture of its menu and its own icon (the data's art.png and icon.png).
 * What to copy and where is told here (the guide) and in a text file in the
 * folder. The language of the games and of the app is chosen here too
 * (AppLanguage), and a problem reported (Report).
 */
public class CopyActivity extends Activity {
    private static final String[] kGames = DataFolder.games();
    private static final int kChooseFolder = 1;
    private static final int kAskStorage = 2;
    // What the data is in, beside its manifest and version: all that a new
    // copy replaces.
    private static final String[] kParts = {"assets", "fonts", "original_game_1999"};
    // Room left free beside the data.
    private static final long kSpare = 64L << 20;

    private LauncherView view;
    private TextView allow;
    private TextView choose;
    private TextView play;
    private TextView language;
    private boolean working;
    // The game being prepared or played (DataFolder).
    private String game = DataFolder.kKings;

    @Override
    protected void attachBaseContext(Context base) {
        super.attachBaseContext(AppLanguage.in(base));
    }

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        build();
        if (saved == null) askOfFailure();
    }

    // Also on coming back from the settings, or from copying the folder.
    @Override
    protected void onResume() {
        super.onResume();
        if (!working) look();
    }

    private SharedPreferences settings() {
        return getSharedPreferences(DataFolder.kSettings, MODE_PRIVATE);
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
            show(getString(R.string.storage_needed, DataFolder.kName, getApplicationInfo().loadLabel(getPackageManager())), true, own);
            return;
        }
        DataFolder.writeGuide(this);
        if (anyReady()) {
            offer(getString(R.string.which_game));
        } else if (own) {
            start(this::moveOwn);
        } else {
            show(getString(R.string.data_needed) + "\n\n" + states(), false, false);
        }
    }

    private boolean anyReady() {
        for (String which : kGames) if (ready(which)) return true;
        return false;
    }

    // A game's name, as the launcher shows it.
    private String name(String which) {
        return getString(which.equals(DataFolder.kKings) ? R.string.game_kings
                         : which.equals(DataFolder.kClones) ? R.string.game_clones : R.string.game_conquerors);
    }

    // Whether a game's data is in the shared folder, of this build's version.
    private boolean ready(String which) {
        final File data = DataFolder.sharedData(this, which);
        return data != null && DataFolder.version(new File(data, "version.txt")) == BuildConfig.DATA_VERSION;
    }

    // How each game's data stands, a line for each.
    private String states() {
        final StringBuilder out = new StringBuilder();
        for (String which : kGames) {
            if (out.length() > 0) out.append('\n');
            out.append(name(which)).append(": ").append(state(which));
        }
        return out.toString();
    }

    private String state(String which) {
        final File data = DataFolder.sharedData(this, which);
        if (data == null) return getString(R.string.state_missing, DataFolder.place(which));
        final int version = DataFolder.version(new File(data, "version.txt"));
        if (version == 0) return getString(R.string.state_incomplete, DataFolder.place(which));
        if (version != BuildConfig.DATA_VERSION) {
            return getString(R.string.state_version, version, BuildConfig.DATA_VERSION);
        }
        return getString(R.string.state_ready);
    }

    // The games, under `text`.
    private void offer(String text) {
        language.setText(getString(R.string.language, languageName(chosenLanguage())));
        view.games(text);
        if (BuildConfig.GALACTIC) {
            offer(view.clones, DataFolder.kClones);
        } else {
            offer(view.kings, DataFolder.kKings);
            offer(view.conquerors, DataFolder.kConquerors);
        }
    }

    // A game's card: to play it, or to read what its data lacks.
    private void offer(LauncherView.Card card, String which) {
        final boolean ready = ready(which);
        final File data = DataFolder.sharedData(this, which);
        card.show(name(which), ready ? lastSaved(which) : state(which), picture(data, "art.png"),
                  picture(data, "icon.png"), ready);
        card.setOnClickListener(v -> {
            if (ready) begin(which);
            else guide();
        });
    }

    private static Bitmap picture(File data, String name) {
        return data == null ? null : BitmapFactory.decodeFile(new File(data, name).getPath());
    }

    // When the game was last saved, or that it is ready.
    private String lastSaved(String which) {
        final File[] saves = new File(DataFolder.home(which), "SaveGame").listFiles(
            file -> file.getName().toLowerCase(Locale.ROOT).endsWith(".gam"));
        long last = 0;
        for (File save : saves == null ? new File[0] : saves) last = Math.max(last, save.lastModified());
        if (last == 0) return getString(R.string.state_ready_line);
        return getString(R.string.last_saved, DateFormat.getDateTimeInstance(
            DateFormat.MEDIUM, DateFormat.SHORT, getResources().getConfiguration().getLocales().get(0))
            .format(new Date(last)));
    }

    // The languages to choose from: the data's own, those added to either game
    // that is ready, and those the app is written in.
    private List<String> languages() {
        final TreeSet<String> all = new TreeSet<>(Arrays.asList(AppLanguage.kWritten));
        for (String which : kGames) {
            if (!ready(which)) continue;
            all.addAll(DataFolder.languages(this, which));
            all.add(DataFolder.ownLanguage(this, which));
        }
        all.remove("");
        return new ArrayList<>(all);
    }

    // The one chosen, or else the games' own.
    private String chosenLanguage() {
        String chosen = AppLanguage.chosen(this);
        for (String which : kGames) {
            if (chosen.isEmpty() && ready(which)) chosen = DataFolder.ownLanguage(this, which);
        }
        return chosen.isEmpty() ? getResources().getConfiguration().getLocales().get(0).getLanguage() : chosen;
    }

    private boolean speaks(String which, String code) {
        return DataFolder.ownLanguage(this, which).equals(code) || DataFolder.languages(this, which).contains(code);
    }

    private String languageName(String code) {
        final Locale own = Locale.forLanguageTag(code);
        final String name = own.getDisplayLanguage(own);   // each in its own words
        return name.isEmpty() ? code : name.substring(0, 1).toUpperCase(own) + name.substring(1);
    }

    // A language as the list shows it, with what of it there is.
    private String languageLine(String code) {
        String only = getString(R.string.language_app);
        int games = 0, with = 0;
        for (String which : kGames) {
            if (!ready(which)) continue;
            ++games;
            if (!speaks(which, code)) continue;
            ++with;
            only = name(which);
        }
        return with == games && games > 0 ? languageName(code)
                                          : getString(R.string.language_only, languageName(code), only);
    }

    private AlertDialog.Builder dialog(int title) {
        return new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert).setTitle(title);
    }

    private void chooseLanguage() {
        final List<String> codes = languages();
        final String[] names = new String[codes.size()];
        for (int i = 0; i < names.length; ++i) names[i] = languageLine(codes.get(i));
        dialog(R.string.language_title)
            .setSingleChoiceItems(names, codes.indexOf(chosenLanguage()), (shown, at) -> {
                shown.dismiss();
                // Kept before the screen is made again in it.
                settings().edit().putString(DataFolder.kLanguage, codes.get(at)).commit();
                recreate();
            })
            .setNeutralButton(R.string.language_add, (shown, at) ->
                dialog(R.string.language_add).setMessage(R.string.language_how)
                    .setPositiveButton(android.R.string.ok, null).show())
            .setNegativeButton(android.R.string.cancel, null)
            .show();
    }

    // Offers to report it when the app last ended in a failure, once.
    private void askOfFailure() {
        final ApplicationExitInfo end = Report.failure(this);
        if (end == null || Build.VERSION.SDK_INT < 30
            || end.getTimestamp() <= settings().getLong("failure_asked", 0)) return;
        settings().edit().putLong("failure_asked", end.getTimestamp()).apply();
        dialog(R.string.report).setMessage(R.string.report_failure)
            .setPositiveButton(R.string.report, (shown, at) -> report())
            .setNegativeButton(R.string.report_no, null).show();
    }

    private void tell(int words) {
        dialog(R.string.report).setMessage(words).setPositiveButton(android.R.string.ok, null).show();
    }

    private void openIssue(Uri issue) {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, issue));
        } catch (ActivityNotFoundException e) {
            tell(R.string.report_no_browser);
        }
    }

    // A problem put in the player's words: opened on GitHub with the log and
    // the rest, or shared as a file.
    private void report() {
        // The dialog's own look, not the launcher's.
        final Context look = dialog(R.string.report).getContext();
        final EditText title = new EditText(look);
        title.setHint(R.string.report_title);
        title.setSingleLine(true);
        final EditText said = new EditText(look);
        said.setHint(R.string.report_said);
        said.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_MULTI_LINE
            | InputType.TYPE_TEXT_FLAG_CAP_SENTENCES);
        for (EditText field : new EditText[] {title, said}) {
            field.setImeOptions(EditorInfo.IME_FLAG_NO_EXTRACT_UI);   // the form stays in sight
        }
        final TextView note = new TextView(look);
        note.setText(R.string.report_note);
        final LinearLayout form = new LinearLayout(this);
        form.setOrientation(LinearLayout.VERTICAL);
        final int side = Math.round(22 * getResources().getDisplayMetrics().density);
        form.setPadding(side, side / 3, side, 0);
        form.addView(title);
        form.addView(said);
        form.addView(note);
        final ScrollView scroll = new ScrollView(this);
        scroll.addView(form);
        final String data = "- Data: " + states().replace("\n", "; ") + "\n- Language: " + chosenLanguage() + "\n";
        dialog(R.string.report).setView(scroll)
            .setPositiveButton(R.string.report_open, (shown, at) -> {
                final String words = said.getText().toString().trim();
                final String name = title.getText().toString().trim();
                openIssue(Report.write(this, name.isEmpty() ? getString(R.string.report_untitled) : name, words, data,
                                       Report.save(this, words, data)));
            })
            .setNeutralButton(R.string.report_share, (shown, at) -> {
                final String words = title.getText().toString().trim() + "\n" + said.getText().toString().trim();
                final Report.Saved saved = Report.save(this, words.trim(), data);
                if (saved == null) {
                    tell(R.string.report_unsaved);
                    return;
                }
                final Intent send = new Intent(Intent.ACTION_SEND).setType("text/plain")
                    .putExtra(Intent.EXTRA_STREAM, saved.uri).putExtra(Intent.EXTRA_SUBJECT, saved.name)
                    .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                send.setClipData(ClipData.newRawUri(saved.name, saved.uri));
                startActivity(Intent.createChooser(send, getString(R.string.report_share)));
            })
            .setNegativeButton(android.R.string.cancel, null).show();
    }

    // What to copy and where, over how the data stands now.
    private void guide() {
        final String text = DataFolder.guide(this);
        dialog(R.string.how_to_copy)
            .setMessage(DataFolder.allowed(this) ? states() + "\n\n" + text : text)
            .setPositiveButton(android.R.string.ok, null)
            .show();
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
        view = new LauncherView(this, Report.version());
        view.only(BuildConfig.GALACTIC ? new LauncherView.Card[] {view.clones}
                                       : new LauncherView.Card[] {view.kings, view.conquerors});
        allow = view.addAction(R.string.allow_storage, v -> ask());
        choose = view.addAction(R.string.choose_folder, v ->
            startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE), kChooseFolder));
        play = view.addAction(R.string.play_anyway, v -> {
            settings().edit().putBoolean("own_copy", true).apply();
            play();
        });
        language = view.addTool(v -> chooseLanguage());
        language.setText(getString(R.string.language, languageName(chosenLanguage())));
        view.addTool(v -> guide()).setText(R.string.how_to_copy);
        view.addTool(v -> report()).setText(R.string.report);
        setContentView(view);
        view.setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
    }

    // The words, and the buttons beneath them; `ask` offers the way to the
    // shared folder, `playable` to play with the app's own copy.
    private void show(String text, boolean ask, boolean playable) {
        view.words(text);
        allow.setVisibility(ask ? View.VISIBLE : View.GONE);
        choose.setVisibility(playable ? View.GONE : View.VISIBLE);
        play.setVisibility(playable ? View.VISIBLE : View.GONE);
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
            game = DataFolder.byEdition(source.has("edition.txt") ? String.join("", lines(source, "edition.txt")) : null);
            // Each app takes its own games' data only.
            if (!Arrays.asList(kGames).contains(game)) throw new Problem(getString(BuildConfig.GALACTIC ? R.string.not_data_galactic : R.string.not_data));
            if (DataFolder.allowed(this)) {
                install(source, DataFolder.home(game));
                return;
            }
            // The app's own storage holds The Age of Kings alone.
            if (DataFolder.apart(game)) throw new Problem(getString(BuildConfig.GALACTIC ? R.string.not_data_galactic : R.string.not_data));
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
        view.progress(getString(R.string.reading), 0);
        new Thread(() -> {
            try {
                work.run();
                runOnUiThread(this::play);
            } catch (IOException | RuntimeException e) {
                Log.e("OpenAoK", "preparing the game data", e);
                final String why = e instanceof Problem ? e.getMessage() : getString(R.string.unreadable);
                runOnUiThread(() -> {
                    working = false;
                    if (anyReady()) offer(why);
                    else show(why, false, ownVersion() == BuildConfig.DATA_VERSION);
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
                for (String made : new String[] {DataFolder.kPackage, DataFolder.kConquerorsPackage,
                                                 DataFolder.kClonesPackage}) {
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
                throw new Problem(getString(BuildConfig.GALACTIC ? R.string.not_data_galactic : R.string.not_data));
            }
            out.add(new Item(Long.parseLong(parts[0], 16), Long.parseLong(parts[1]), parts[2]));
        }
        if (out.isEmpty()) throw new Problem(getString(BuildConfig.GALACTIC ? R.string.not_data_galactic : R.string.not_data));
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
                view.progress(getString(words, mb, all), permille);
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
            throw new Problem(getString(BuildConfig.GALACTIC ? R.string.not_data_galactic : R.string.not_data));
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
