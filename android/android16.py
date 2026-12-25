#!/usr/bin/env python3
"""Makes the generated Capacitor project target Android 16, so newer phones do not warn that the app is old.
Such apps draw behind the system bars, so the page is kept clear of the bars and the keyboard. usage: android16.py <android dir>"""
import os, sys
root = sys.argv[1]

def swap(path, old, new):
    p = os.path.join(root, path); s = open(p).read()
    if s.count(old) != 1: sys.exit(f"{path}: expected exactly one {old!r}")
    open(p, "w").write(s.replace(old, new))

swap("variables.gradle", "targetSdkVersion = 34", "targetSdkVersion = 36")
swap("app/src/main/AndroidManifest.xml", 'android:launchMode="singleTask"',
     'android:launchMode="singleTask"\n            android:windowSoftInputMode="adjustResize"')
swap("app/src/main/java/uk/drkathiravan/mmpharma/MainActivity.java", "public class MainActivity extends BridgeActivity {}", """\
import android.content.res.Configuration;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle state) {
        super.onCreate(state);
        if (Build.VERSION.SDK_INT < 35) return;      // older phones keep the page clear of the bars by themselves
        ViewCompat.setOnApplyWindowInsetsListener(findViewById(android.R.id.content), (v, insets) -> {
            Insets i = insets.getInsets(WindowInsetsCompat.Type.systemBars()
                    | WindowInsetsCompat.Type.displayCutout() | WindowInsetsCompat.Type.ime());
            v.setPadding(i.left, i.top, i.right, i.bottom);
            return WindowInsetsCompat.CONSUMED;
        });
        colourBars();
    }

    @Override
    public void onConfigurationChanged(Configuration c) {
        super.onConfigurationChanged(c);
        if (Build.VERSION.SDK_INT >= 35) colourBars();
    }

    /** The same background as the page (--foil in style.css), with bar icons that can be read on it. */
    private void colourBars() {
        boolean dark = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES;
        View content = findViewById(android.R.id.content);
        content.setBackgroundColor(dark ? 0xFF0B1220 : 0xFFEBEEED);
        WindowInsetsControllerCompat c = WindowCompat.getInsetsController(getWindow(), content);
        c.setAppearanceLightStatusBars(!dark);
        c.setAppearanceLightNavigationBars(!dark);
    }
}""")
print("targets Android 16")
