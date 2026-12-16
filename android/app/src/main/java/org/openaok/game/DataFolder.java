package org.openaok.game;

import android.Manifest;
import android.content.Context;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Environment;
import android.system.ErrnoException;
import android.system.Os;
import android.util.Log;

import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;

/**
 * Where the game's data is, and the player's own files. Both are in the folder
 * aokandroidevolved at the top of the phone's storage, which a computer or a
 * file manager reaches, once the player lets the app read it; the game plays
 * straight from there. Without that leave it plays from a copy in the app's
 * own storage.
 *
 * The Conquerors is a game of its own, kept whole in the folder aoc inside
 * that one: its data, and its saved games, which The Age of Kings cannot read.
 *
 * arguments.txt in the folder, if there is one, holds the engine's command
 * line, an argument a line (--fps, say).
 */
final class DataFolder {
    static final String kName = "aokandroidevolved";
    // The names android/package.py gives the data, found inside the folder too.
    static final String kPackage = "OpenAoK-data";

    // The games, as the launcher hands the chosen one to the game's activity.
    static final String kKings = "aok";
    static final String kConquerors = "aoc";
    static final String kGame = "game";
    static final String kConquerorsPackage = "OpenAoC-data";

    private DataFolder() {}

    // A game's own folder: its data and the player's files.
    static File home(String game) {
        return kConquerors.equals(game) ? new File(shared(), kConquerors) : shared();
    }

    // Its name, as the player finds it on the phone.
    static String place(String game) {
        return kConquerors.equals(game) ? kName + "/" + kConquerors : kName;
    }

    // What to copy into the folder and how.
    static String guide(Context context) {
        return context.getString(R.string.guide, kPackage, place(kKings), kConquerorsPackage, place(kConquerors));
    }

    // Both games' folders made, and the guide left in the first as a text
    // file, for whoever opens it from a computer.
    static void writeGuide(Context context) {
        home(kConquerors).mkdirs();
        File file = new File(shared(), context.getString(R.string.guide_file));
        // Windows' own line ends: Notepad of old shows no others.
        byte[] text = (guide(context) + "\n").replace("\n", "\r\n").getBytes(StandardCharsets.UTF_8);
        try {
            if (file.isFile() && Arrays.equals(Files.readAllBytes(file.toPath()), text)) return;
            Files.write(file.toPath(), text);
        } catch (IOException e) {
            Log.e("OpenAoK", "writing the guide", e);
        }
    }

    static File shared() {
        return new File(Environment.getExternalStorageDirectory(), kName);
    }

    // The app's own copy.
    static File own(Context context) {
        return new File(context.getFilesDir(), "game");
    }

    static File ownMarker(Context context) {
        return new File(own(context), ".installed");
    }

    // Whether the app may read and write the shared folder.
    static boolean allowed(Context context) {
        if (Build.VERSION.SDK_INT >= 30) return Environment.isExternalStorageManager();
        return context.checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE)
            == PackageManager.PERMISSION_GRANTED;
    }

    // A game's data in the shared folder, complete or not, or null.
    static File sharedData(Context context, String game) {
        if (!allowed(context)) return null;
        String made = kConquerors.equals(game) ? kConquerorsPackage : kPackage;
        for (File root : new File[] {home(game), new File(shared(), made)}) {
            if (new File(root, "manifest.txt").isFile()) return root;
        }
        return null;
    }

    // The version a file holds, or 0 when there is none.
    static int version(File file) {
        try {
            return Integer.parseInt(new String(Files.readAllBytes(file.toPath()), StandardCharsets.UTF_8).trim());
        } catch (IOException | NumberFormatException e) {
            return 0;
        }
    }

    // Tells the engine where its data and the player's files are (src/main.cpp,
    // src/hal/Platform.cpp), before its library runs.
    static void tellEngine(Context context, String game) {
        File data = sharedData(context, game);
        File home = home(game);
        try {
            if (data != null && version(new File(data, "version.txt")) == BuildConfig.DATA_VERSION) {
                new File(data, "build").mkdirs();
                Os.setenv("OPENAOK_DATA", data.getPath(), true);
            } else {
                Os.setenv("OPENAOK_DATA", own(context).getPath(), true);
            }
            if (allowed(context) && (home.isDirectory() || home.mkdirs())) {
                if (!kConquerors.equals(game)) takeUserFiles(context);
                Os.setenv("OPENAOK_USER", home.getPath(), true);
            }
        } catch (ErrnoException e) {
            Log.e("OpenAoK", "naming the data folder", e);
        }
    }

    // The player's files from before the shared folder, all of them at the top
    // of the app's own storage: each is copied once to where the engine now
    // looks, never over one already there, and the old one is left.
    private static void takeUserFiles(Context context) {
        File[] old = context.getFilesDir().listFiles(File::isFile);
        if (old == null) return;
        for (File file : old) {
            String name = file.getName().toLowerCase(Locale.ROOT);
            String kind = name.endsWith(".gam") || name.endsWith(".mgl") ? "SaveGame"
                        : name.endsWith(".scn") || name.endsWith(".scx") ? "Scenario"
                        : name.endsWith(".cpn") ? "Campaign"
                        : name.endsWith(".per") || name.endsWith(".ai") ? "AI"
                        : name.endsWith(".txt") ? "Profile" : null;
            if (kind == null) continue;
            File to = new File(new File(shared(), kind), file.getName());
            if (to.exists()) continue;
            try {
                to.getParentFile().mkdirs();
                Files.copy(file.toPath(), to.toPath());
            } catch (IOException e) {
                Log.e("OpenAoK", "copying " + file.getName(), e);
            }
        }
    }

    static String[] arguments(Context context) {
        List<String> out = new ArrayList<>();
        File file = new File(shared(), "arguments.txt");
        if (allowed(context) && file.isFile()) {
            try {
                for (String line : Files.readAllLines(file.toPath(), StandardCharsets.UTF_8)) {
                    if (!line.trim().isEmpty()) out.add(line.trim());
                }
            } catch (IOException e) {
                Log.e("OpenAoK", "reading arguments.txt", e);
            }
        }
        return out.toArray(new String[0]);
    }
}
