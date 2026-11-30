package org.lamboorg.ultra;

import android.app.Activity;
import android.app.DownloadManager;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.Settings;

import java.io.BufferedReader;
import java.io.File;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;

/**
 * App updates from inside the app: checks the newest release on GitHub, the site shows an
 * "app update · install" note, one tap downloads the new APK (same signing key) and opens the installer.
 */
final class Updater {
    private static final String BASE = "https://github.com/Lamboorg/lamboorg-apps/releases/latest/download/";
    static volatile int latest = 0;
    static volatile String state = "";   // "", "downloading", "failed"
    private static long lastCheck = 0, dlId = -1;
    private static boolean wantInstall = false;

    static boolean available() { return latest > BuildConfig.VERSION_CODE; }

    static String json() {
        return "{\"available\":" + available() + ",\"current\":\"" + BuildConfig.VERSION_NAME + "\",\"latest\":" + latest + ",\"state\":\"" + state + "\"}";
    }

    /** at most every 6 hours; onNew runs on the UI thread when there's a newer app */
    static void check(Activity a, Runnable onNew) {
        if (System.currentTimeMillis() - lastCheck < 6 * 3600 * 1000L) return;
        lastCheck = System.currentTimeMillis();
        new Thread(() -> {
            try {
                HttpURLConnection c = (HttpURLConnection) new URL(BASE + "android-version.txt").openConnection();
                c.setInstanceFollowRedirects(true); c.setConnectTimeout(8000); c.setReadTimeout(8000);
                if (c.getResponseCode() != 200) return;
                String s; try (BufferedReader r = new BufferedReader(new InputStreamReader(c.getInputStream()))) { s = r.readLine(); }
                int n = Integer.parseInt(s.trim());
                if (n > latest) latest = n;
                if (available()) a.runOnUiThread(onNew);
            } catch (Exception ignored) { lastCheck = 0; }
        }).start();
    }

    /** one tap: allow installs from this app if needed, download, open the installer */
    static void install(Activity a, Runnable changed) {
        if (Build.VERSION.SDK_INT >= 26 && !a.getPackageManager().canRequestPackageInstalls()) {
            wantInstall = true;   // Android asks once: "allow installing apps from Lamboorg"
            a.startActivity(new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + a.getPackageName())));
            return;
        }
        wantInstall = false;
        if ("downloading".equals(state)) return;
        DownloadManager dm = (DownloadManager) a.getSystemService(Context.DOWNLOAD_SERVICE);
        File old = new File(a.getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS), "lamboorg-update.apk");
        if (old.exists()) old.delete();
        DownloadManager.Request req = new DownloadManager.Request(Uri.parse(BASE + "Lamboorg-Ultra.apk"))
                .setTitle("Lamboorg Ultra update")
                .setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE)
                .setDestinationInExternalFilesDir(a, Environment.DIRECTORY_DOWNLOADS, "lamboorg-update.apk");
        BroadcastReceiver done = new BroadcastReceiver() {
            @Override public void onReceive(Context c, Intent i) {
                if (i.getLongExtra(DownloadManager.EXTRA_DOWNLOAD_ID, -2) != dlId) return;
                try { c.unregisterReceiver(this); } catch (Exception ignored) { }
                Uri u = dm.getUriForDownloadedFile(dlId);
                if (u == null) { state = "failed"; changed.run(); return; }
                state = "";
                Intent inst = new Intent(Intent.ACTION_VIEW).setDataAndType(u, "application/vnd.android.package-archive")
                        .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
                try { c.startActivity(inst); } catch (Exception e) { state = "failed"; }
                changed.run();
            }
        };
        IntentFilter f = new IntentFilter(DownloadManager.ACTION_DOWNLOAD_COMPLETE);
        if (Build.VERSION.SDK_INT >= 33) a.registerReceiver(done, f, Context.RECEIVER_EXPORTED); else a.registerReceiver(done, f);
        dlId = dm.enqueue(req); state = "downloading"; changed.run();
    }

    /** back from the "allow installs" screen: carry on if it was allowed */
    static void resume(Activity a, Runnable changed) {
        if (wantInstall && (Build.VERSION.SDK_INT < 26 || a.getPackageManager().canRequestPackageInstalls())) install(a, changed);
    }
}
