package org.openaok.game;

import android.content.Context;
import android.content.res.Configuration;

import java.util.Locale;

/**
 * The language chosen in the launcher (DataFolder.kLanguage), for the app's own
 * words too: its screens and the touch buttons' dialog. The app is written in
 * kWritten; another language leaves it in English. With nothing chosen it
 * follows the phone.
 */
final class AppLanguage {
    static final String[] kWritten = {"es", "en"};

    private AppLanguage() {}

    static String chosen(Context context) {
        return context.getSharedPreferences(DataFolder.kSettings, Context.MODE_PRIVATE)
            .getString(DataFolder.kLanguage, "");
    }

    static Context in(Context base) {
        final String code = chosen(base);
        if (code.isEmpty()) return base;
        final Configuration configuration = new Configuration();
        configuration.setLocale(Locale.forLanguageTag(code));
        return base.createConfigurationContext(configuration);
    }
}
