package bd.shobdokosh.offline;

import android.app.Activity;
import android.os.Bundle;
import android.webkit.*;
import android.view.View;
import java.io.ByteArrayInputStream;
import java.util.Collections;

public class MainActivity extends Activity {
 private WebView web;
 private static final String HOME = "https://appassets.androidplatform.net/assets/index.html";
 @android.annotation.SuppressLint("SetJavaScriptEnabled") // Bundled quiz/search only; no remote scripts or JavaScript bridge.
 @Override public void onCreate(Bundle state) {
  super.onCreate(state);
  web = new WebView(this);
  // Respect status/navigation bars, including edge-to-edge enforcement on Android 15.
  web.setOnApplyWindowInsetsListener((v, i) -> {
   v.setPadding(i.getSystemWindowInsetLeft(), i.getSystemWindowInsetTop(),
       i.getSystemWindowInsetRight(), i.getSystemWindowInsetBottom());
   return i;
  });
  setContentView(web);
  WebSettings settings = web.getSettings();
  settings.setJavaScriptEnabled(true);
  settings.setDomStorageEnabled(true);
  settings.setAllowFileAccess(false);
  settings.setAllowContentAccess(false);
  settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);

  web.setWebViewClient(new WebViewClient() {
   @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
    String path = r.getUrl().getPath();
    if ("appassets.androidplatform.net".equals(r.getUrl().getHost()) &&
        "https".equals(r.getUrl().getScheme()) && path != null &&
        path.startsWith("/assets/") && !path.contains("..")) {
      String file = path.substring(8);
      String mime = file.endsWith(".html") ? "text/html" :
          file.endsWith(".png") ? "image/png" : "text/plain";
      try { return new WebResourceResponse(mime, "UTF-8", getAssets().open(file)); }
      catch (java.io.IOException ignored) { }
    }
    return new WebResourceResponse("text/plain", "UTF-8", 404, "Not Found",
        Collections.emptyMap(), new ByteArrayInputStream(new byte[0]));
   }
   @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
    return !"appassets.androidplatform.net".equals(r.getUrl().getHost());
   }
  });
  if (state == null || web.restoreState(state) == null) web.loadUrl(HOME);
 }
 @Override protected void onSaveInstanceState(Bundle out) { web.saveState(out); super.onSaveInstanceState(out); }
 @Override public void onBackPressed() { if (web.canGoBack()) web.goBack(); else super.onBackPressed(); }
 @Override protected void onDestroy() { web.destroy(); super.onDestroy(); }
}
