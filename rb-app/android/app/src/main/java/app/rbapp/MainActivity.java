package app.rbapp;

import android.Manifest;
import android.app.Activity;
import android.content.ComponentName;
import android.content.ContentResolver;
import android.content.ContentValues;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.MediaStore;
import android.util.Base64;
import android.util.Log;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.webkit.ConsoleMessage;
import android.webkit.JavascriptInterface;
import android.webkit.PermissionRequest;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;

import java.io.BufferedInputStream;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.regex.Pattern;
import java.util.zip.GZIPInputStream;

import org.json.JSONArray;
import org.json.JSONObject;

/** Hosts the interface in assets/ on a private https origin and gives it what a page can't do alone. */
public class MainActivity extends Activity {
    private static final String HOST = "rbapp.local", HOME = "https://" + HOST + "/index.html";
    /** Mirrors tools/serve.mjs: the only places the relay may reach. */
    private static final Pattern ALLOWED = Pattern.compile("(users|avatar|thumbnails|assetdelivery)\\.roblox\\.com|[\\w-]+\\.rbxcdn\\.com");
    private static final int PERMS = 1, PICK = 2;
    private static final String[] ICONS = {"glass", "neon", "gold", "ice", "sunset", "mint", "grape", "mono"};
    private WebView web;
    private PermissionRequest asking;
    private ValueCallback<Uri[]> picking;
    private int top, bottom;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        Window w = getWindow();
        if (Build.VERSION.SDK_INT >= 30) w.setDecorFitsSystemWindows(false);
        else w.getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
        w.setNavigationBarContrastEnforced(false);
        FrameLayout root = new FrameLayout(this);
        web = new WebView(this);
        web.setBackgroundColor(Color.TRANSPARENT);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        root.addView(web, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        setContentView(root);
        root.setOnApplyWindowInsetsListener((v, in) -> { insets(in); return in; });

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setTextZoom(100);
        web.addJavascriptInterface(new Bridge(), "RBNative");
        web.setWebViewClient(new Client());
        web.setWebChromeClient(new Chrome());
        if ((getApplicationInfo().flags & android.content.pm.ApplicationInfo.FLAG_DEBUGGABLE) != 0) WebView.setWebContentsDebuggingEnabled(true);
        if (Build.VERSION.SDK_INT >= 33) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(0, this::back);
        web.loadUrl(HOME);
    }

    private void insets(WindowInsets in) {
        float d = getResources().getDisplayMetrics().density;
        int ime = 0;
        if (Build.VERSION.SDK_INT >= 30) {
            android.graphics.Insets b = in.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
            top = Math.round(b.top / d); bottom = Math.round(b.bottom / d);
            if (in.isVisible(WindowInsets.Type.ime())) { ime = in.getInsets(WindowInsets.Type.ime()).bottom; bottom = 0; }
        } else { top = Math.round(in.getSystemWindowInsetTop() / d); bottom = Math.round(in.getStableInsetBottom() / d); ime = Math.max(0, in.getSystemWindowInsetBottom() - in.getStableInsetBottom()); }
        FrameLayout.LayoutParams p = (FrameLayout.LayoutParams) web.getLayoutParams();
        if (p.bottomMargin != ime) { p.bottomMargin = ime; web.setLayoutParams(p); }
        pushInsets();
    }
    private void pushInsets() { web.evaluateJavascript("document.documentElement.style.setProperty('--sat','" + top + "px');document.documentElement.style.setProperty('--sab','" + bottom + "px')", null); }

    private void back() { web.evaluateJavascript("!!(window.rbBack&&window.rbBack())", r -> { if (!"true".equals(r)) moveTaskToBack(true); }); }
    @Override @SuppressWarnings("deprecation") public void onBackPressed() { back(); }
    @Override protected void onPause() { super.onPause(); web.onPause(); }
    @Override protected void onResume() { super.onResume(); web.onResume(); }
    @Override protected void onDestroy() { web.destroy(); super.onDestroy(); }

    private class Client extends WebViewClient {
        @Override public void onPageFinished(WebView v, String url) { pushInsets(); }
        @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
            if (HOST.equals(r.getUrl().getHost())) return false;
            try { startActivity(new Intent(Intent.ACTION_VIEW, r.getUrl())); } catch (Exception ignored) { }
            return true;
        }
        @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
            Uri u = r.getUrl();
            if (!HOST.equals(u.getHost())) return null;
            String path = u.getPath() == null || u.getPath().equals("/") ? "/index.html" : u.getPath();
            if (path.equals("/rbx")) return relay(u);
            try { return new WebResourceResponse(mime(path), null, 200, "OK", Map.of("Cache-Control", "no-cache"), getAssets().open(path.substring(1))); }
            catch (IOException e) { return answer(404, new byte[0]); }
        }
    }
    private static String mime(String p) {
        String e = p.substring(p.lastIndexOf('.') + 1);
        switch (e) { case "html": return "text/html"; case "js": case "mjs": return "text/javascript"; case "css": return "text/css"; case "wasm": return "application/wasm"; case "woff2": return "font/woff2"; case "webp": return "image/webp"; default: return "application/octet-stream"; }
    }
    private static WebResourceResponse answer(int code, byte[] b) { return new WebResourceResponse("application/octet-stream", null, code, code == 200 ? "OK" : "Error", Map.of("Cache-Control", "no-store"), new ByteArrayInputStream(b)); }

    /** Fetches a public Roblox address for the page. Model files never change, so they are kept; the rest falls back to the last copy when offline. */
    private WebResourceResponse relay(Uri req) {
        try {
            Uri t = Uri.parse(req.getQueryParameter("u"));
            if (!"https".equals(t.getScheme()) || t.getHost() == null || !ALLOWED.matcher(t.getHost()).matches()) return answer(403, new byte[0]);
            String fmt = req.getQueryParameter("f"), name = t.getQueryParameter("rb_name");
            StringBuilder key = new StringBuilder();
            for (byte b : MessageDigest.getInstance("SHA-256").digest((t + "|" + fmt).getBytes(StandardCharsets.UTF_8))) key.append(String.format("%02x", b));
            File dir = new File(getCacheDir(), "rbx"), f = new File(dir, key.toString());
            dir.mkdirs();
            if (t.getHost().startsWith("assetdelivery") && f.exists()) return answer(200, Files.readAllBytes(f.toPath()));
            int code; byte[] body;
            try {
                HttpURLConnection c = (HttpURLConnection) new URL(name == null ? t.toString() : t.buildUpon().clearQuery().build().toString()).openConnection();
                c.setConnectTimeout(12000); c.setReadTimeout(25000);
                if (fmt != null && fmt.matches("avatar_\\w+")) c.setRequestProperty("Roblox-AssetFormat", fmt);
                if (name != null) { c.setDoOutput(true); c.setRequestProperty("Content-Type", "application/json"); try (OutputStream o = c.getOutputStream()) { o.write(new JSONObject().put("usernames", new JSONArray().put(name)).put("excludeBannedUsers", true).toString().getBytes(StandardCharsets.UTF_8)); } }
                code = c.getResponseCode();
                try (InputStream in = code < 400 ? c.getInputStream() : c.getErrorStream()) { body = in == null ? new byte[0] : read(in); }
                c.disconnect();
            } catch (IOException e) { return f.exists() ? answer(200, Files.readAllBytes(f.toPath())) : answer(502, new byte[0]); }
            if (code == 200) { File tmp = File.createTempFile("d", null, dir); try (FileOutputStream o = new FileOutputStream(tmp)) { o.write(body); } if (!tmp.renameTo(f)) tmp.delete(); }
            return answer(code, body);
        } catch (Exception e) { Log.w("RBApp", "relay", e); return answer(502, new byte[0]); }
    }
    private static byte[] read(InputStream raw) throws IOException {
        BufferedInputStream in = new BufferedInputStream(raw);
        in.mark(2); int a = in.read(), b = in.read(); in.reset();
        InputStream s = a == 0x1f && b == 0x8b ? new GZIPInputStream(in) : in;
        ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] buf = new byte[32768]; int n;
        while ((n = s.read(buf)) > 0) o.write(buf, 0, n);
        return o.toByteArray();
    }

    private class Chrome extends WebChromeClient {
        @Override public void onPermissionRequest(PermissionRequest r) { runOnUiThread(() -> {
            if (!HOST.equals(r.getOrigin().getHost())) { r.deny(); return; }
            List<String> need = new ArrayList<>();
            for (String x : r.getResources()) { String p = perm(x); if (p != null && checkSelfPermission(p) != PackageManager.PERMISSION_GRANTED) need.add(p); }
            if (need.isEmpty()) settle(r); else { asking = r; requestPermissions(need.toArray(new String[0]), PERMS); }
        }); }
        @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
            if (picking != null) picking.onReceiveValue(null);
            picking = cb;
            try { startActivityForResult(p.createIntent(), PICK); return true; } catch (Exception e) { picking = null; return false; }
        }
        @Override public boolean onConsoleMessage(ConsoleMessage m) { Log.i("RBApp", m.message() + " @" + m.sourceId() + ":" + m.lineNumber()); return true; }
    }
    private static String perm(String res) { return PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(res) ? Manifest.permission.CAMERA : PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(res) ? Manifest.permission.RECORD_AUDIO : null; }
    /** Everything asked for has to be allowed; the page retries with the camera alone if the microphone was refused. */
    private void settle(PermissionRequest r) {
        List<String> ok = new ArrayList<>();
        for (String x : r.getResources()) { String p = perm(x); if (p != null && checkSelfPermission(p) == PackageManager.PERMISSION_GRANTED) ok.add(x); }
        if (ok.size() == r.getResources().length) r.grant(ok.toArray(new String[0])); else r.deny();
    }
    @Override public void onRequestPermissionsResult(int code, String[] p, int[] g) { super.onRequestPermissionsResult(code, p, g); if (code == PERMS && asking != null) { settle(asking); asking = null; } }
    @Override protected void onActivityResult(int code, int result, Intent data) { super.onActivityResult(code, result, data); if (code == PICK && picking != null) { picking.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(result, data)); picking = null; } }

    private class Bridge {
        private Uri uri; private OutputStream out; private String type;
        @JavascriptInterface public void begin(String name, String mime) {
            type = mime; ContentValues v = new ContentValues();
            v.put(MediaStore.Video.Media.DISPLAY_NAME, name); v.put(MediaStore.Video.Media.MIME_TYPE, mime); v.put(MediaStore.Video.Media.RELATIVE_PATH, "Movies/RB App"); v.put(MediaStore.Video.Media.IS_PENDING, 1);
            try { ContentResolver r = getContentResolver(); uri = r.insert(MediaStore.Video.Media.getContentUri(MediaStore.VOLUME_EXTERNAL_PRIMARY), v); out = r.openOutputStream(uri); } catch (Exception e) { Log.w("RBApp", "save", e); out = null; }
        }
        @JavascriptInterface public boolean chunk(String b64) { try { if (out == null) return false; out.write(Base64.decode(b64, Base64.DEFAULT)); return true; } catch (Exception e) { return false; } }
        @JavascriptInterface public boolean finish(boolean share) {
            try {
                if (out == null) return false;
                out.close(); out = null; ContentValues v = new ContentValues(); v.put(MediaStore.Video.Media.IS_PENDING, 0); getContentResolver().update(uri, v, null, null);
                if (share) { Intent i = new Intent(Intent.ACTION_SEND).setType(type).putExtra(Intent.EXTRA_STREAM, uri).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION); runOnUiThread(() -> startActivity(Intent.createChooser(i, null))); }
                return true;
            } catch (Exception e) { Log.w("RBApp", "save", e); return false; }
        }
        @JavascriptInterface public void setIcon(String k) {
            PackageManager pm = getPackageManager(); boolean known = false; for (String i : ICONS) known |= i.equals(k); if (!known) return;
            pm.setComponentEnabledSetting(new ComponentName(MainActivity.this, "app.rbapp.Icon_" + k), PackageManager.COMPONENT_ENABLED_STATE_ENABLED, PackageManager.DONT_KILL_APP);
            for (String i : ICONS) if (!i.equals(k)) pm.setComponentEnabledSetting(new ComponentName(MainActivity.this, "app.rbapp.Icon_" + i), PackageManager.COMPONENT_ENABLED_STATE_DISABLED, PackageManager.DONT_KILL_APP);
        }
        @JavascriptInterface public void haptic(int k) { runOnUiThread(() -> web.performHapticFeedback(k > 1 ? android.view.HapticFeedbackConstants.LONG_PRESS : k > 0 ? android.view.HapticFeedbackConstants.VIRTUAL_KEY : android.view.HapticFeedbackConstants.CLOCK_TICK)); }
        @JavascriptInterface public void bars(boolean darkIcons) { runOnUiThread(() -> { if (Build.VERSION.SDK_INT >= 30) { int f = WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS | WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS; WindowInsetsController c = getWindow().getInsetsController(); if (c != null) c.setSystemBarsAppearance(darkIcons ? f : 0, f); } }); }
    }
}
