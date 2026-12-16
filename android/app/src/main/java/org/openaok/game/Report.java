package org.openaok.game;

import android.app.ActivityManager;
import android.app.ApplicationExitInfo;
import android.content.ContentValues;
import android.content.Context;
import android.net.Uri;
import android.os.Build;
import android.provider.MediaStore;
import android.util.DisplayMetrics;
import android.util.Log;

import java.io.BufferedReader;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Date;
import java.util.List;
import java.util.Locale;

/**
 * A report of a problem, for the project's issues on GitHub: what the player
 * says, the phone, the app and its data, how the app last ended and the engine's
 * log of the last game. It is opened in the browser as an issue written but not
 * sent: the player reads it there, with their own account, and sends it or not.
 * An address holds only the end of the log, so the whole goes in a text file in
 * the phone's Downloads, to attach there or to share in any other way.
 */
final class Report {
    private static final String kIssues = "https://github.com/codepdbh/openaok-android-evolved/issues/new";
    // GitHub refuses an address much past this.
    private static final int kLongest = 7000;
    private static final int kLogLines = 3000;      // of a game, its last
    private static final int kTraceLines = 200;

    private Report() {}

    // How the app last ended, when that was a failure; null otherwise.
    static ApplicationExitInfo failure(Context context) {
        if (Build.VERSION.SDK_INT < 30) return null;
        final ActivityManager manager = context.getSystemService(ActivityManager.class);
        final List<ApplicationExitInfo> ends = manager.getHistoricalProcessExitReasons(null, 0, 1);
        if (ends.isEmpty()) return null;
        final int reason = ends.get(0).getReason();
        return reason == ApplicationExitInfo.REASON_CRASH || reason == ApplicationExitInfo.REASON_CRASH_NATIVE
            || reason == ApplicationExitInfo.REASON_ANR ? ends.get(0) : null;
    }

    // The last lines of a text, with the addresses of network games blotted out.
    private static List<String> lines(InputStream in, int most) throws IOException {
        final ArrayDeque<String> out = new ArrayDeque<>();
        try (BufferedReader reader = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8))) {
            String line;
            while ((line = reader.readLine()) != null) {
                if (line.contains("[Perf]")) continue;
                if (out.size() == most) out.removeFirst();
                out.add(line.replaceAll("\\b\\d{1,3}(\\.\\d{1,3}){3}\\b", "x.x.x.x"));
            }
        }
        return new ArrayList<>(out);
    }

    // What the engine printed in a game: its file, or nothing.
    private static List<String> game(Context context, String name) {
        final File file = new File(new File(DataFolder.shared(), DataFolder.kLogs), name);
        if (!DataFolder.allowed(context) || !file.isFile()) return new ArrayList<>();
        try {
            return lines(new FileInputStream(file), kLogLines);
        } catch (IOException e) {
            return new ArrayList<>();
        }
    }

    // The app's own errors in the system's log, which it may read.
    private static List<String> system() {
        try {
            return lines(new ProcessBuilder("logcat", "-d", "-v", "time", "*:W").redirectErrorStream(true)
                             .start().getInputStream(), kTraceLines);
        } catch (IOException e) {
            return new ArrayList<>();
        }
    }

    // Where the engine was when it failed: the names in the system's record of
    // it, which is not text (Android 12 and later).
    private static List<String> trace(Context context) {
        final List<String> out = new ArrayList<>();
        final ApplicationExitInfo end = failure(context);
        if (end == null || Build.VERSION.SDK_INT < 31) return out;
        try (InputStream in = end.getTraceInputStream()) {
            if (in == null) return out;
            final byte[] buffer = new byte[1 << 16];
            final ByteArrayOutputStream whole = new ByteArrayOutputStream();
            int n;
            while ((n = in.read(buffer)) > 0) whole.write(buffer, 0, n);
            for (String run : whole.toString("ISO-8859-1").split("[^\\x20-\\x7e\\n]+|\n")) {
                if (run.length() < 5 || !run.matches(".*(SIG|abort|lib[A-Za-z0-9_+-]+\\.so|_Z|::|\\.java:|at ).*")) continue;
                out.add(run);
                if (out.size() == kTraceLines) break;
            }
        } catch (IOException e) {
            Log.e("OpenAoK", "reading the record of the failure", e);
        }
        return out;
    }

    private static String facts(Context context, String data) {
        final ActivityManager.MemoryInfo memory = new ActivityManager.MemoryInfo();
        context.getSystemService(ActivityManager.class).getMemoryInfo(memory);
        final DisplayMetrics screen = context.getResources().getDisplayMetrics();
        String text = "- App: " + version() + "\n"
            + "- Android " + Build.VERSION.RELEASE + " (API " + Build.VERSION.SDK_INT + ")\n"
            + "- " + Build.MANUFACTURER + " " + Build.MODEL + ", " + (memory.totalMem >> 20) + " MB, "
            + screen.widthPixels + "x" + screen.heightPixels + "\n" + data;
        final ApplicationExitInfo end = failure(context);
        if (end != null && Build.VERSION.SDK_INT >= 30) {
            text += "- Last exit: reason " + end.getReason() + ", status " + end.getStatus()
                + (end.getDescription() == null ? "" : ", " + end.getDescription()) + "\n";
        }
        return text;
    }

    static String version() {
        return BuildConfig.VERSION_NAME + " " + BuildConfig.COMMIT;
    }

    private static String text(String heading, List<String> lines) {
        return lines.isEmpty() ? "" : "\n== " + heading + "\n" + String.join("\n", lines) + "\n";
    }

    // The whole report in a text file in the phone's Downloads, or null when
    // it could not be written.
    static final class Saved {
        final Uri uri;
        final String name;

        private Saved(Uri uri, String name) {
            this.uri = uri;
            this.name = name;
        }
    }

    static Saved save(Context context, String said, String data) {
        final String name = "openaok-" + new SimpleDateFormat("yyyyMMdd-HHmmss", Locale.ROOT).format(new Date()) + ".txt";
        final String whole = said + "\n\n" + facts(context, data) + text("failure", trace(context))
            + text("last game", game(context, DataFolder.kLog)) + text("game before", game(context, DataFolder.kLogBefore))
            + text("system", system());
        final ContentValues values = new ContentValues();
        values.put(MediaStore.Downloads.DISPLAY_NAME, name);
        values.put(MediaStore.Downloads.MIME_TYPE, "text/plain");
        try {
            final Uri uri = context.getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values);
            if (uri == null) return null;
            try (OutputStream out = context.getContentResolver().openOutputStream(uri)) {
                out.write(whole.getBytes(StandardCharsets.UTF_8));
            }
            return new Saved(uri, name);
        } catch (IOException | RuntimeException e) {
            Log.e("OpenAoK", "writing the report", e);
            return null;
        }
    }

    // The address of the issue, written: `said` is the player's, `data` the
    // lines on the games' data, `saved` the whole report, or null.
    static Uri write(Context context, String title, String said, String data, Saved saved) {
        String start = said + "\n\n---\n" + facts(context, data);
        if (saved != null) start += "\n" + context.getString(R.string.report_attach, saved.name) + "\n";
        final List<String> log = new ArrayList<>(game(context, DataFolder.kLog));
        log.addAll(trace(context));
        // The end of the log, as much as the address holds.
        String tail = "";
        Uri address = address(title, start);
        for (int i = log.size() - 1; i >= 0; --i) {
            tail = log.get(i) + "\n" + tail;
            final Uri longer = address(title, start + "\n```\n" + tail + "```\n");
            if (longer.toString().length() > kLongest) break;
            address = longer;
        }
        return address;
    }

    private static Uri address(String title, String body) {
        return Uri.parse(kIssues).buildUpon().appendQueryParameter("title", title)
            .appendQueryParameter("body", body).build();
    }
}
