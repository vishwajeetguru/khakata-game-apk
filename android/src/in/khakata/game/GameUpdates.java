package in.khakata.game;

import android.app.AlertDialog;
import android.app.PendingIntent;
import android.content.ActivityNotFoundException;
import android.content.Context;
import android.content.DialogInterface;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageInfo;
import android.content.pm.PackageInstaller;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;
import android.widget.ProgressBar;
import android.widget.Toast;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.lang.ref.WeakReference;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import javax.net.ssl.HttpsURLConnection;
import org.json.JSONObject;

/** The WebView never executes remote update content. Android owns the final install approval. */
final class GameUpdates {
    private static final String ROOT = "/vishwajeetguru/khakata-game-apk/releases/download/";
    private static final URI FEED = URI.create("https://raw.githubusercontent.com/vishwajeetguru/khakata-game-apk/android-update-channel/updates/stable.json");
    private static final long MAX_APK = 240L * 1024 * 1024;
    private static final int MAX_FEED = 32768;
    static final String PACKAGE_ID = "in.khakata.game.android";
    private static WeakReference<GameUpdates> active = new WeakReference<>(null);
    private final GameActivity activity;
    private final ExecutorService io = Executors.newSingleThreadExecutor();
    private final SharedPreferences prefs;
    private boolean foreground, disposed, busy, firstResume = true;
    private long shown;
    private Update deferred, waitingPermission, installing;
    private Intent pendingConfirmation;
    private AlertDialog dialog;

    GameUpdates(GameActivity activity) {
        this.activity = activity;
        prefs = activity.getSharedPreferences("native_updates", Context.MODE_PRIVATE);
        active = new WeakReference<>(this);
    }

    void resume() {
        foreground = true;
        if (pendingConfirmation != null) {
            Intent confirmation = pendingConfirmation;
            pendingConfirmation = null;
            openConfirmation(confirmation);
        }
        if (waitingPermission != null) {
            Update update = waitingPermission;
            waitingPermission = null;
            if (activity.getPackageManager().canRequestPackageInstalls()) install(update);
            else if (update.required) prompt(update);
        } else if (deferred != null) {
            Update update = deferred;
            deferred = null;
            prompt(update);
        }
        if (firstResume) {
            firstResume = false;
            check(false);
        }
    }
    void pause() { foreground = false; }
    void destroy() {
        disposed = true;
        io.shutdownNow();
        if (dialog != null) dialog.dismiss();
        if (active.get() == this) active.clear();
    }

    void check(final boolean manual) {
        if (disposed || !PACKAGE_ID.equals(activity.getPackageName())) return;
        if (busy) {
            if (manual) note("Checking for an update…");
            return;
        }
        long now = System.currentTimeMillis();
        long last = prefs.getLong("last_check", 0);
        if (!manual && last > 0 && now >= last && now - last < 60L * 60 * 1000) return;
        busy = true;
        if (manual) note("Checking for an update…");
        io.execute(new Runnable() {
            @Override public void run() {
                try {
                    final Update result = parse(readFeed(), info().versionCode);
                    activity.runOnUiThread(new Runnable() {
                        @Override public void run() {
                            if (disposed) return;
                            busy = false;
                            // A fetched mandatory update must not be bypassed on immediate relaunch.
                            prefs.edit().putLong("last_check", result==null?System.currentTimeMillis():0).apply();
                            if (result == null) { if (manual) note("You're up to date."); return; }
                            if (manual || result.required || shown != result.version) prompt(result);
                        }
                    });
                } catch (Exception error) {
                    activity.runOnUiThread(new Runnable() {
                        @Override public void run() {
                            if (disposed) return;
                            busy = false;
                            if (manual) note("Update check unavailable. You can keep playing offline.");
                        }
                    });
                }
            }
        });
    }

    private void prompt(final Update update) {
        if (disposed) return;
        if (!foreground) { deferred = update; return; }
        if (dialog != null && dialog.isShowing()) return;
        shown = update.version;
        AlertDialog.Builder b = new AlertDialog.Builder(activity)
            .setTitle(update.required ? "Update required" : "KHAKATA update available")
            .setMessage("Version " + update.name + " · " + ((update.size + 999999) / 1000000)
                + " MB\n\nDownload here, then confirm installation in Android. Your game save stays in this app.")
            .setCancelable(!update.required)
            .setPositiveButton("Update", new DialogInterface.OnClickListener() {
                @Override public void onClick(DialogInterface d, int which) { request(update); }
            })
            .setNegativeButton(update.required ? "Exit game" : "Later", new DialogInterface.OnClickListener() {
                @Override public void onClick(DialogInterface d, int which) { if (update.required) activity.finish(); }
            });
        dialog = b.show();
    }

    private void request(Update update) {
        if (busy || disposed) return;
        if (activity.getPackageManager().canRequestPackageInstalls()) {
            install(update);
        } else {
            waitingPermission = update;
            try {
                activity.startActivity(new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                    Uri.parse("package:" + activity.getPackageName())));
            } catch (ActivityNotFoundException failure) {
                waitingPermission = null;
                note("Android did not offer install permission.");
                if (update.required) activity.finish();
            }
        }
    }

    private void install(final Update update) {
        if (busy || disposed) return;
        busy = true;
        installing = update;
        final ProgressBar progress = new ProgressBar(activity, null, android.R.attr.progressBarStyleHorizontal);
        progress.setMax(100);
        dialog = new AlertDialog.Builder(activity).setTitle("Downloading KHAKATA update")
            .setView(progress).setCancelable(false).create();
        if (foreground) dialog.show();
        io.execute(new Runnable() {
            @Override public void run() {
                File temporary = null;
                try {
                    temporary = File.createTempFile("khakata-", ".apk", activity.getCacheDir());
                    download(update, temporary, progress);
                    verifyArchive(update, temporary);
                    sendToInstaller(update, temporary);
                } catch (Exception failure) {
                    activity.runOnUiThread(new Runnable() {
                        @Override public void run() { finishAttempt("Update could not be verified or downloaded.", update); }
                    });
                } finally {
                    if (temporary != null) temporary.delete();
                }
            }
        });
    }

    private static final class Update {
        final int version;
        final String name;
        final long size;
        final String sha;
        final URI url;
        final boolean required;
        Update(int version, String name, long size, String sha, URI url, boolean required) {
            this.version=version;this.name=name;this.size=size;this.sha=sha;this.url=url;this.required=required;
        }
    }

    static Update parse(byte[] bytes, int installed) throws Exception {
        if (bytes.length > MAX_FEED) throw new IllegalArgumentException("Feed size");
        JSONObject obj = new JSONObject(new String(bytes, StandardCharsets.UTF_8));
        if (obj.getInt("schema") != 1 || !PACKAGE_ID.equals(obj.getString("packageName")))
            throw new IllegalArgumentException("Wrong update channel");
        int version = obj.getInt("versionCode");
        int minimum = obj.getInt("minSupportedVersionCode");
        if (version < 1 || minimum < 1 || minimum > version) throw new IllegalArgumentException("Version range");
        if (version <= installed) return null;
        String name = obj.getString("versionName");
        long size = obj.getLong("apkBytes");
        String sha = obj.getString("sha256");
        URI uri = URI.create(obj.getString("apkUrl"));
        if (!name.matches("[A-Za-z0-9._-]{1,40}") || size < 1024 || size > MAX_APK ||
            !sha.matches("[a-f0-9]{64}") || !validStart(uri)) throw new IllegalArgumentException("Invalid update");
        return new Update(version, name, size, sha, uri, installed < minimum);
    }

    static boolean validStart(URI uri) {
        return safeBase(uri) && "github.com".equals(uri.getHost()) && uri.getRawQuery() == null
            && uri.getRawPath() != null && uri.getRawPath().matches(ROOT
            + "[A-Za-z0-9._-]{1,70}/KHAKATA-Android-[A-Za-z0-9._-]{1,70}\\.apk");
    }
    static boolean validRedirect(URI uri) {
        return validStart(uri) || (safeBase(uri)
            && ("release-assets.githubusercontent.com".equals(uri.getHost())
                || "objects.githubusercontent.com".equals(uri.getHost())));
    }
    private static boolean safeBase(URI uri) {
        return "https".equals(uri.getScheme()) && uri.getHost()!=null && uri.getRawUserInfo()==null
            && uri.getRawFragment()==null && (uri.getPort()==-1 || uri.getPort()==443);
    }
    private static HttpsURLConnection connect(URI uri, boolean release) throws Exception {
        for (int hop=0;hop<=4;hop++) {
            HttpsURLConnection c=(HttpsURLConnection)uri.toURL().openConnection();
            c.setConnectTimeout(9000);c.setReadTimeout(release?20000:9000);
            c.setUseCaches(false);c.setInstanceFollowRedirects(false);
            c.setRequestProperty("Accept-Encoding","identity");
            try {
                int code=c.getResponseCode();
                if(code==200)return c;
                if(!release || (code!=301&&code!=302&&code!=303&&code!=307&&code!=308))
                    throw new IllegalStateException("Unexpected response");
                String location=c.getHeaderField("Location");
                if(location==null)throw new IllegalStateException("Redirect without URL");
                URI next=uri.resolve(location);
                if(!validRedirect(next))throw new IllegalStateException("Unexpected download host");
                uri=next;
            } catch (Exception ex) { c.disconnect();throw ex; }
            c.disconnect();
        }
        throw new IllegalStateException("Too many redirects");
    }
    private static byte[] readFeed() throws Exception {
        HttpsURLConnection c=connect(FEED,false);
        try(InputStream in=c.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){
            byte[] buffer=new byte[4096];
            for(int n;(n=in.read(buffer))!=-1;){
                if(out.size()+n>MAX_FEED)throw new IllegalStateException("Feed size");
                out.write(buffer,0,n);
            }
            return out.toByteArray();
        }finally{c.disconnect();}
    }
    private void download(final Update update, File file, final ProgressBar progress) throws Exception {
        HttpsURLConnection c=connect(update.url,true);
        try(InputStream in=c.getInputStream();FileOutputStream out=new FileOutputStream(file)){
            MessageDigest digest=MessageDigest.getInstance("SHA-256");
            long expected=c.getContentLengthLong(),count=0;
            if(expected!=-1&&expected!=update.size)throw new IllegalStateException("Wrong download length");
            byte[] buffer=new byte[65536];
            int last=-1;
            for(int n;(n=in.read(buffer))!=-1;){
                if(Thread.currentThread().isInterrupted())throw new InterruptedException();
                count+=n;if(count>update.size)throw new IllegalStateException("Download exceeds size");
                out.write(buffer,0,n);digest.update(buffer,0,n);
                final int percent=(int)(100*count/update.size);
                if(percent!=last){last=percent;activity.runOnUiThread(new Runnable(){
                    @Override public void run(){if(!disposed)progress.setProgress(percent);}
                });}
            }
            if(count!=update.size||!MessageDigest.isEqual(digest.digest(),hex(update.sha)))
                throw new IllegalStateException("Hash or size mismatch");
        }finally{c.disconnect();}
    }
    private static byte[] hex(String s){
        byte[] x=new byte[s.length()/2];
        for(int i=0;i<x.length;i++)x[i]=(byte)Integer.parseInt(s.substring(i*2,i*2+2),16);
        return x;
    }
    private int certFlags() { return Build.VERSION.SDK_INT>=28?PackageManager.GET_SIGNING_CERTIFICATES:PackageManager.GET_SIGNATURES; }
    private PackageInfo info() throws Exception { return activity.getPackageManager().getPackageInfo(activity.getPackageName(),certFlags()); }
    private Signature[] certs(PackageInfo p) {
        return Build.VERSION.SDK_INT>=28 && p.signingInfo!=null?p.signingInfo.getApkContentsSigners():p.signatures;
    }
    private void verifyArchive(Update update, File apk) throws Exception {
        PackageInfo current=info();
        PackageInfo next=activity.getPackageManager().getPackageArchiveInfo(apk.getAbsolutePath(),certFlags());
        if(next==null||!activity.getPackageName().equals(next.packageName)||next.versionCode!=update.version
            ||next.versionCode<=current.versionCode)throw new IllegalStateException("Package or version mismatch");
        Signature[] own=certs(current),remote=certs(next);
        if(own==null||remote==null||own.length!=1||remote.length!=1||!own[0].equals(remote[0]))
            throw new SecurityException("Signed by another certificate");
    }
    private void sendToInstaller(Update update, File verified) throws Exception {
        PackageInstaller installer=activity.getPackageManager().getPackageInstaller();
        PackageInstaller.SessionParams params=new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
        params.setAppPackageName(activity.getPackageName());params.setSize(update.size);
        if(Build.VERSION.SDK_INT>=31)params.setRequireUserAction(PackageInstaller.SessionParams.USER_ACTION_REQUIRED);
        int id=installer.createSession(params);boolean committed=false;
        try(PackageInstaller.Session session=installer.openSession(id)){
            try(InputStream in=new java.io.FileInputStream(verified);OutputStream out=session.openWrite("base.apk",0,update.size)){
                byte[] buffer=new byte[65536];
                for(int n;(n=in.read(buffer))!=-1;)out.write(buffer,0,n);
                session.fsync(out);
            }
            Intent callback=new Intent(activity,UpdateReceiver.class);
            int mutable=Build.VERSION.SDK_INT>=31?PendingIntent.FLAG_MUTABLE:0;
            PendingIntent p=PendingIntent.getBroadcast(activity,id,callback,PendingIntent.FLAG_UPDATE_CURRENT|mutable);
            session.commit(p.getIntentSender());
            committed=true;
        }finally{if(!committed)installer.abandonSession(id);}
    }
    private void note(String message) {
        if(!disposed&&foreground)Toast.makeText(activity,message,Toast.LENGTH_LONG).show();
    }
    private void finishAttempt(String message,Update retry) {
        if(disposed)return;
        busy=false;installing=null;if(dialog!=null)dialog.dismiss();
        note(message);
        if(retry!=null&&retry.required){
            if(foreground)prompt(retry);else deferred=retry;
        }
    }
    private void openConfirmation(Intent confirmation) {
        try{activity.startActivity(confirmation);}
        catch(ActivityNotFoundException error){finishAttempt("Android could not open the install confirmation.",installing);}
    }
    static void installerResult(Intent message) {
        GameUpdates instance=active.get();
        if(instance==null||instance.disposed)return;
        int status=message.getIntExtra(PackageInstaller.EXTRA_STATUS,PackageInstaller.STATUS_FAILURE);
        if(status==PackageInstaller.STATUS_PENDING_USER_ACTION){
            Intent confirmation=message.getParcelableExtra(Intent.EXTRA_INTENT);
            if(instance.dialog!=null)instance.dialog.dismiss();
            if(confirmation==null){instance.finishAttempt("Install confirmation unavailable.",instance.installing);return;}
            if(instance.foreground)instance.openConfirmation(confirmation);
            else instance.pendingConfirmation=confirmation;
        }else instance.finishAttempt(status==PackageInstaller.STATUS_SUCCESS?"KHAKATA updated.":"Update not installed.",
            status==PackageInstaller.STATUS_SUCCESS?null:instance.installing);
    }
}
