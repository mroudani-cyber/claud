package ma.faris4.app;

import android.app.Activity;
import android.content.Intent;
import android.content.res.AssetManager;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;

/** Hosts the Faris 4 web app offline. Files are served from assets/www under a
 *  private https origin so the page is a secure context (WebCrypto) and keeps
 *  its own localStorage. */
public class MainActivity extends Activity {
    static final String HOST = "app.faris4.local";
    static final String HOME = "https://" + HOST + "/index.html";
    private WebView web;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        web = new WebView(this);
        web.setBackgroundColor(0xFF2B1A10);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setMediaPlaybackRequiresUserGesture(true);
        s.setUserAgentString(s.getUserAgentString() + " Faris4App/1.0");
        web.setWebViewClient(new Client(getAssets()));
        setContentView(web);
        if (state != null) web.restoreState(state);
        else web.loadUrl(HOME);
    }

    @Override
    protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        web.saveState(out);
    }

    @Override
    public void onBackPressed() {
        web.evaluateJavascript("window.__back?window.__back():false", v -> {
            if (!"true".equals(v)) MainActivity.super.onBackPressed();
        });
    }

    static class Client extends WebViewClient {
        private final AssetManager assets;
        private static final Map<String, String> TYPES = new HashMap<>();
        static {
            TYPES.put("html", "text/html");
            TYPES.put("js", "text/javascript");
            TYPES.put("css", "text/css");
            TYPES.put("svg", "image/svg+xml");
            TYPES.put("png", "image/png");
            TYPES.put("jpg", "image/jpeg");
            TYPES.put("hdr", "application/octet-stream");
            TYPES.put("txt", "text/plain");
            TYPES.put("woff2", "font/woff2");
            TYPES.put("json", "application/json");
            TYPES.put("webmanifest", "application/manifest+json");
        }
        Client(AssetManager a) { assets = a; }

        @Override
        public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest req) {
            Uri u = req.getUrl();
            if (!HOST.equals(u.getHost())) return null;
            String path = u.getPath();
            if (path == null || path.equals("/")) path = "/index.html";
            if (path.contains("..")) return notFound();
            String ext = path.substring(path.lastIndexOf('.') + 1);
            String type = TYPES.containsKey(ext) ? TYPES.get(ext) : "application/octet-stream";
            try {
                InputStream in = assets.open("www" + path);
                WebResourceResponse r = new WebResourceResponse(type, type.startsWith("text") ? "utf-8" : null, in);
                Map<String, String> h = new HashMap<>();
                h.put("Cache-Control", "no-cache");
                r.setResponseHeaders(h);
                return r;
            } catch (IOException e) {
                return notFound();
            }
        }

        private WebResourceResponse notFound() {
            return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", null, null);
        }

        @Override
        public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
            Uri u = req.getUrl();
            if (HOST.equals(u.getHost())) return false;
            try { view.getContext().startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Exception ignored) { }
            return true;
        }
    }
}
