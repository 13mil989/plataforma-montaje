package io.github.mil989.montaje;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.DownloadManager;
import android.content.ActivityNotFoundException;
import android.content.ContentResolver;
import android.content.ContentValues;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.graphics.Typeface;
import android.net.Uri;
import android.os.Bundle;
import android.os.Environment;
import android.print.PrintAttributes;
import android.print.PrintManager;
import android.provider.MediaStore;
import android.util.Base64;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.CookieManager;
import android.webkit.GeolocationPermissions;
import android.webkit.JavascriptInterface;
import android.webkit.MimeTypeMap;
import android.webkit.URLUtil;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;

import androidx.webkit.WebViewCompat;
import androidx.webkit.WebViewFeature;

import java.io.OutputStream;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * Plataforma de Montaje para Android.
 * Abre la plataforma web a pantalla completa (sin navegador) y le agrega lo que un WebView no trae solo:
 * selector de archivos (IFC, fotos y cámara), descargas a la carpeta Descargas, ventanas separadas y reportes
 * (con imprimir / guardar como PDF), ubicación GPS y el botón Atrás.
 */
public class MainActivity extends Activity {

    static final String INICIO = BuildConfig.INICIO;   // usuarios: /plataforma-montaje/ · pruebas: /plataforma-montaje/beta/
    static final String HOST = "13mil989.github.io";
    static final String RUTA = "/plataforma-montaje";
    static final int VERSION_PUENTE = 2;          // sube cuando cambie lo que la app le ofrece a la página

    private static final int REQ_ARCHIVO = 10;
    private static final int REQ_PERM_UBIC = 11;
    private static final int REQ_PERM_CAMARA = 12;

    private FrameLayout raiz;
    private WebView web;
    private final List<Ventana> ventanas = new ArrayList<>();

    private ValueCallback<Uri[]> archivoCb;
    private Uri fotoUri;
    private WebChromeClient.FileChooserParams archivoParams;

    private String ubicOrigen;
    private GeolocationPermissions.Callback ubicCb;

    private long ultimoAtras = 0;

    /** Script que corre antes que la página: guarda las descargas que la plataforma arma en memoria (blob:/data:). */
    static final String SCRIPT_DESCARGAS =
        "(function(){if(window.__appDl)return;window.__appDl=1;" +
        "var M=new Map(),oc=URL.createObjectURL.bind(URL);" +
        "URL.createObjectURL=function(o){var u=oc(o);try{if(o instanceof Blob){M.set(u,o);setTimeout(function(){M.delete(u)},180000);}}catch(e){}return u;};" +
        "function guardar(h,n){var p=M.has(h)?Promise.resolve(M.get(h)):fetch(h).then(function(r){return r.blob()});" +
        "p.then(function(b){var fr=new FileReader();fr.onload=function(){var s=String(fr.result),i=s.indexOf(',');" +
        "AndroidApp.guardarArchivo(s.slice(i+1),n||'archivo',b.type||'');};fr.readAsDataURL(b);})" +
        ".catch(function(e){alert('No se pudo guardar el archivo: '+e);});}" +
        "function maneja(a){var h=a.href||'';if(a.hasAttribute('download')&&(h.indexOf('blob:')===0||h.indexOf('data:')===0)){guardar(h,a.getAttribute('download'));return true;}return false;}" +
        "var ck=HTMLAnchorElement.prototype.click;HTMLAnchorElement.prototype.click=function(){if(maneja(this))return;return ck.apply(this,arguments);};" +
        "document.addEventListener('click',function(e){var a=e.target&&e.target.closest&&e.target.closest('a[download]');if(a&&maneja(a)){e.preventDefault();e.stopPropagation();}},true);" +
        "})();";

    // ------------------------------------------------------------------ ciclo de vida
    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle estado) {
        super.onCreate(estado);
        raiz = new FrameLayout(this);
        raiz.setBackgroundColor(Color.WHITE);
        web = nuevoWeb(false);
        raiz.addView(web, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        crearCarga();
        setContentView(raiz);

        CookieManager.getInstance().setAcceptCookie(true);
        CookieManager.getInstance().setAcceptThirdPartyCookies(web, true);

        if (WebViewFeature.isFeatureSupported(WebViewFeature.DOCUMENT_START_SCRIPT)) {
            WebViewCompat.addDocumentStartJavaScript(web, SCRIPT_DESCARGAS, Collections.singleton("https://" + HOST));
        }

        vigilarRed();
        if (estado != null) web.restoreState(estado);
        else web.loadUrl(urlDe(getIntent()));
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        Uri u = intent.getData();
        if (u != null && esPlataforma(u)) web.loadUrl(u.toString());
    }

    @Override
    protected void onSaveInstanceState(Bundle s) {
        super.onSaveInstanceState(s);
        web.saveState(s);
    }

    @Override
    protected void onPause() { super.onPause(); web.onPause(); CookieManager.getInstance().flush(); }

    @Override
    protected void onResume() { super.onResume(); web.onResume(); }

    private String urlDe(Intent i) {
        Uri u = i != null ? i.getData() : null;
        return u != null && esPlataforma(u) ? u.toString() : INICIO;
    }

    static boolean esPlataforma(Uri u) {
        return u != null && "https".equals(u.getScheme()) && HOST.equalsIgnoreCase(u.getHost())
            && u.getPath() != null && u.getPath().startsWith(RUTA);
    }

    // ------------------------------------------------------------------ WebView
    @SuppressLint({"SetJavaScriptEnabled", "AddJavascriptInterface"})
    private WebView nuevoWeb(boolean hija) {
        WebView w = new WebView(this);
        WebSettings s = w.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setJavaScriptCanOpenWindowsAutomatically(true);
        s.setSupportMultipleWindows(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setGeolocationEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(true);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setTextZoom(100);                                  // que el tamaño de letra del sistema no desacomode la plataforma
        s.setUseWideViewPort(true);
        s.setLoadWithOverviewMode(true);
        s.setBuiltInZoomControls(hija);
        s.setDisplayZoomControls(false);
        s.setUserAgentString(s.getUserAgentString() + " PlataformaMontajeApp/" + VERSION_PUENTE);
        w.setLayerType(View.LAYER_TYPE_HARDWARE, null);
        w.addJavascriptInterface(new Puente(w), "AndroidApp");
        w.setWebViewClient(new Cliente(hija));
        w.setWebChromeClient(new Cromo());
        w.setDownloadListener((url, ua, disp, mime, largo) -> descargarUrl(url, ua, disp, mime));
        return w;
    }

    private class Cliente extends WebViewClient {
        final boolean hija;
        Cliente(boolean hija) { this.hija = hija; }

        @Override
        public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest req) {
            return decidir(v, req.getUrl());
        }

        boolean decidir(WebView v, Uri u) {
            String esq = u.getScheme() == null ? "" : u.getScheme();
            if (esq.equals("about") || esq.equals("blob") || esq.equals("data") || esq.equals("javascript")) return false;
            if (esPlataforma(u)) {
                if (hija) { cerrarVentana(v); web.loadUrl(u.toString()); return true; }
                return false;
            }
            // archivos de la obra (enlaces firmados), mapas, correo, teléfono, WhatsApp…: en la app que corresponda
            abrirFuera(u);
            if (hija) cerrarVentana(v);
            return true;
        }

        @Override
        public void onPageFinished(WebView v, String url) {
            if (!WebViewFeature.isFeatureSupported(WebViewFeature.DOCUMENT_START_SCRIPT)) v.evaluateJavascript(SCRIPT_DESCARGAS, null);
            if (hija) v.evaluateJavascript("window.print=function(){AndroidApp.imprimir()};", null);
            if (!hija && url != null && esPlataforma(Uri.parse(url))) { reintentos = 0; revisarPagina(v); }
            CookieManager.getInstance().flush();
        }

        @Override
        public void onPageStarted(WebView v, String url, android.graphics.Bitmap fav) {
            if (!hija && url != null && url.startsWith("https://")) { enError = false; if (esPlataforma(Uri.parse(url))) mostrarCarga(); }
        }

        @Override
        public void onReceivedError(WebView v, WebResourceRequest req, WebResourceError err) {
            if (!req.isForMainFrame() || hija) return;
            String desc = String.valueOf(err.getDescription());
            int cod = err.getErrorCode();
            // avisos internos que no son falta de señal (carga cancelada por otra, caché, esquema no web): no se muestra la pantalla de error
            if (desc.contains("ERR_ABORTED") || desc.contains("ERR_CACHE_MISS") || cod == ERROR_UNSUPPORTED_SCHEME) return;
            mostrarError(v, cod, desc, String.valueOf(req.getUrl()));
        }
    }

    // ------------------------------------------------------------------ sin conexión: aviso con diagnóstico y reintentos solos
    private boolean enError = false;
    private int reintentos = 0;
    private final android.os.Handler hilo = new android.os.Handler(android.os.Looper.getMainLooper());
    private final Runnable reintento = () -> { if (enError) web.loadUrl(INICIO); };

    private void mostrarError(WebView v, int cod, String desc, String url) {
        enError = true;
        ocultarCarga();
        String det = ("Código " + cod + " · " + desc + "<br>" + url).replace("<script", "");
        String html = "<!doctype html><meta name=viewport content='width=device-width,initial-scale=1'>" +
            "<body style='font-family:sans-serif;display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:90vh;color:#333;text-align:center;padding:0 18px'>" +
            "<div style='font-size:56px'>📶</div><h2>Sin conexión</h2><p>No se pudo abrir la Plataforma de Montaje.<br>Reintentando solo… o toca Reintentar.</p>" +
            "<button onclick='AndroidApp.reintentar()' style='font-size:18px;padding:12px 28px;border:0;border-radius:10px;background:#8E3B1F;color:#fff'>Reintentar</button>" +
            "<button onclick='AndroidApp.abrirNavegador()' style='margin-top:12px;font-size:15px;padding:9px 18px;border:1px solid #8E3B1F;border-radius:10px;background:#fff;color:#8E3B1F'>Abrir en el navegador</button>" +
            "<p style='margin-top:28px;font-size:12px;color:#888'>Detalle para soporte:<br>" + det + "<br>WebView " + versionWebView() + " · app " + VERSION_PUENTE + "</p></body>";
        v.loadDataWithBaseURL("about:blank", html, "text/html", "utf-8", null);
        if (reintentos < 3) { hilo.postDelayed(reintento, new int[]{2000, 5000, 10000}[reintentos]); reintentos++; }
    }

    // ------------------------------------------------------------------ pantalla de carga (la primera vez la plataforma tarda en bajar)
    private LinearLayout carga;
    private TextView cargaTxt, cargaDet;
    private LinearLayout cargaBotones;
    private int cargaPct = 0;
    private final List<String> erroresJs = new ArrayList<>();
    private final Runnable cargaLenta = () -> { if (carga != null && carga.getVisibility() == View.VISIBLE) avisoCarga("La plataforma está tardando en abrir.", false); };

    private void crearCarga() {
        int marca = getResources().getColor(R.color.ic_fondo, getTheme());
        float d = getResources().getDisplayMetrics().density;
        carga = new LinearLayout(this);
        carga.setOrientation(LinearLayout.VERTICAL);
        carga.setGravity(Gravity.CENTER);
        carga.setBackgroundColor(Color.WHITE);
        carga.setPadding((int) (24 * d), 0, (int) (24 * d), 0);
        carga.setClickable(true);
        TextView tit = new TextView(this);
        tit.setText(getString(R.string.app_name));
        tit.setTextColor(marca); tit.setTextSize(22); tit.setTypeface(Typeface.DEFAULT_BOLD); tit.setGravity(Gravity.CENTER);
        android.widget.ProgressBar rueda = new android.widget.ProgressBar(this);
        rueda.setIndeterminateTintList(android.content.res.ColorStateList.valueOf(marca));
        cargaTxt = new TextView(this);
        cargaTxt.setTextColor(0xFF444444); cargaTxt.setTextSize(16); cargaTxt.setGravity(Gravity.CENTER);
        cargaBotones = new LinearLayout(this);
        cargaBotones.setOrientation(LinearLayout.VERTICAL); cargaBotones.setGravity(Gravity.CENTER); cargaBotones.setVisibility(View.GONE);
        android.widget.Button re = new android.widget.Button(this); re.setText("Reintentar"); re.setAllCaps(false);
        re.setOnClickListener(x -> { reintentos = 0; erroresJs.clear(); web.clearCache(false); web.loadUrl(INICIO); });
        android.widget.Button nav = new android.widget.Button(this); nav.setText("Abrir en el navegador"); nav.setAllCaps(false);
        nav.setOnClickListener(x -> abrirFuera(Uri.parse(INICIO)));
        android.widget.Button ver = new android.widget.Button(this); ver.setText("Ver la plataforma así"); ver.setAllCaps(false);
        ver.setOnClickListener(x -> ocultarCarga());
        cargaBotones.addView(re); cargaBotones.addView(nav); cargaBotones.addView(ver);
        cargaDet = new TextView(this);
        cargaDet.setTextColor(0xFF888888); cargaDet.setTextSize(11); cargaDet.setGravity(Gravity.CENTER); cargaDet.setTextIsSelectable(true);
        carga.addView(tit); carga.addView(rueda); carga.addView(cargaTxt); carga.addView(cargaBotones); carga.addView(cargaDet);
        raiz.addView(carga, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        mostrarCarga();
    }

    private void mostrarCarga() {
        if (carga == null) return;
        cargaPct = 0;
        cargaTxt.setText("Cargando la plataforma…\nLa primera vez puede tardar un poco.");
        cargaBotones.setVisibility(View.GONE); cargaDet.setText("");
        carga.setVisibility(View.VISIBLE);
        hilo.removeCallbacks(cargaLenta); hilo.postDelayed(cargaLenta, 30000);
    }

    private void ocultarCarga() { if (carga != null) carga.setVisibility(View.GONE); hilo.removeCallbacks(cargaLenta); }

    private void progresoCarga(int pct) {
        cargaPct = pct;
        if (carga != null && carga.getVisibility() == View.VISIBLE && cargaBotones.getVisibility() != View.VISIBLE)
            cargaTxt.setText("Cargando la plataforma… " + pct + " %\nLa primera vez puede tardar un poco.");
    }

    /** Al terminar de cargar: si la página quedó vacía (sin texto en pantalla), se avisa con el detalle en lugar de dejar la pantalla en blanco. */
    private void revisarPagina(WebView v) {
        hilo.postDelayed(() -> v.evaluateJavascript(
            "(function(){var b=document.body;return b?String((b.innerText||'').trim().length):'-1'})()",
            r -> {
                int n; try { n = Integer.parseInt(r.replace("\"", "")); } catch (Exception e) { n = -1; }
                if (n > 20) ocultarCarga();
                else avisoCarga("La página abrió vacía.", true);
            }), 1200);
    }

    private void avisoCarga(String msg, boolean vacia) {
        if (carga == null) return;
        carga.setVisibility(View.VISIBLE);
        cargaTxt.setText(msg + "\nToca Reintentar. Si sigue igual, manda captura de esta pantalla.");
        cargaBotones.setVisibility(View.VISIBLE);
        StringBuilder sb = new StringBuilder("\nDetalle para soporte:\n").append(web.getUrl() == null ? INICIO : web.getUrl())
            .append("\nAvance ").append(cargaPct).append(" %").append(vacia ? " · vacía" : " · lenta")
            .append("\nWebView ").append(versionWebView()).append(" · Android ").append(android.os.Build.VERSION.RELEASE).append(" · app ").append(VERSION_PUENTE);
        synchronized (erroresJs) { for (String e : erroresJs) sb.append("\n• ").append(e); }
        cargaDet.setText(sb.toString());
    }

    private String versionWebView() {
        try { android.content.pm.PackageInfo pi = WebView.getCurrentWebViewPackage(); return pi == null ? "?" : pi.packageName + " " + pi.versionName; }
        catch (Exception e) { return "?"; }
    }

    private void vigilarRed() {
        try {
            android.net.ConnectivityManager cm = (android.net.ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
            cm.registerDefaultNetworkCallback(new android.net.ConnectivityManager.NetworkCallback() {
                @Override public void onAvailable(android.net.Network n) { hilo.postDelayed(() -> { if (enError) { reintentos = 0; web.loadUrl(INICIO); } }, 800); }
            });
        } catch (Exception ignored) { }
    }

    private class Cromo extends WebChromeClient {
        @Override
        public void onProgressChanged(WebView v, int pct) { if (v == web) progresoCarga(pct); }

        @Override
        public boolean onConsoleMessage(android.webkit.ConsoleMessage m) {
            if (m.messageLevel() == android.webkit.ConsoleMessage.MessageLevel.ERROR) {
                String t = m.message() + " (" + m.sourceId().replaceAll(".*/", "") + ":" + m.lineNumber() + ")";
                if (t.length() > 220) t = t.substring(0, 220) + "…";
                synchronized (erroresJs) { erroresJs.add(t); if (erroresJs.size() > 6) erroresJs.remove(0); }
            }
            return false;
        }

        @Override
        public boolean onCreateWindow(WebView v, boolean dialogo, boolean gesto, android.os.Message msg) {
            WebView hija = nuevoWeb(true);
            abrirVentana(hija);
            WebView.WebViewTransport t = (WebView.WebViewTransport) msg.obj;
            t.setWebView(hija);
            msg.sendToTarget();
            return true;
        }

        @Override
        public void onCloseWindow(WebView v) { cerrarVentana(v); }

        @Override
        public void onGeolocationPermissionsShowPrompt(String origen, GeolocationPermissions.Callback cb) {
            if (checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED) { cb.invoke(origen, true, false); return; }
            ubicOrigen = origen; ubicCb = cb;
            requestPermissions(new String[]{Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION}, REQ_PERM_UBIC);
        }

        @Override
        public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
            if (archivoCb != null) archivoCb.onReceiveValue(null);
            archivoCb = cb; archivoParams = p;
            if (pideImagen(p) && checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
                requestPermissions(new String[]{Manifest.permission.CAMERA}, REQ_PERM_CAMARA);   // al responder se abre el selector
                return true;
            }
            abrirSelector();
            return true;
        }
    }

    // ------------------------------------------------------------------ ventanas separadas y reportes
    private class Ventana {
        final WebView w; final LinearLayout caja;
        Ventana(WebView w, LinearLayout caja) { this.w = w; this.caja = caja; }
    }

    private void abrirVentana(WebView hija) {
        LinearLayout caja = new LinearLayout(this);
        caja.setOrientation(LinearLayout.VERTICAL);
        caja.setBackgroundColor(Color.WHITE);
        LinearLayout barra = new LinearLayout(this);
        barra.setBackgroundColor(Color.parseColor("#8E3B1F"));
        barra.setGravity(Gravity.CENTER_VERTICAL);
        int pad = dp(8);
        barra.setPadding(pad, pad, pad, pad);
        TextView cerrar = boton("✕  Cerrar");
        cerrar.setOnClickListener(x -> cerrarVentana(hija));
        TextView esp = new TextView(this);
        TextView imprimir = boton("🖨  Imprimir / PDF");
        imprimir.setOnClickListener(x -> imprimir(hija));
        barra.addView(cerrar);
        barra.addView(esp, new LinearLayout.LayoutParams(0, 1, 1f));
        barra.addView(imprimir);
        caja.addView(barra, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        caja.addView(hija, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));
        raiz.addView(caja, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        ventanas.add(new Ventana(hija, caja));
    }

    private TextView boton(String txt) {
        TextView b = new TextView(this);
        b.setText(txt);
        b.setTextColor(Color.WHITE);
        b.setTextSize(16);
        b.setTypeface(Typeface.DEFAULT_BOLD);
        b.setPadding(dp(10), dp(6), dp(10), dp(6));
        return b;
    }

    private void cerrarVentana(WebView w) {
        for (int i = ventanas.size() - 1; i >= 0; i--) {
            Ventana v = ventanas.get(i);
            if (v.w == w) {
                raiz.removeView(v.caja);
                ventanas.remove(i);
                v.w.destroy();
                return;
            }
        }
    }

    private void imprimir(WebView w) {
        PrintManager pm = (PrintManager) getSystemService(Context.PRINT_SERVICE);
        String nombre = "Plataforma de Montaje";
        if (w.getTitle() != null && !w.getTitle().isEmpty()) nombre = w.getTitle();
        pm.print(nombre, w.createPrintDocumentAdapter(nombre), new PrintAttributes.Builder().build());
    }

    // ------------------------------------------------------------------ puente con la página
    private class Puente {
        final WebView w;
        Puente(WebView w) { this.w = w; }

        @JavascriptInterface
        public int version() { return VERSION_PUENTE; }

        @JavascriptInterface
        public void reintentar() { runOnUiThread(() -> { reintentos = 0; web.clearCache(false); web.loadUrl(INICIO); }); }

        @JavascriptInterface
        public void abrirNavegador() { runOnUiThread(() -> abrirFuera(Uri.parse(INICIO))); }

        @JavascriptInterface
        public void imprimir() { runOnUiThread(() -> MainActivity.this.imprimir(w)); }

        @JavascriptInterface
        public void guardarArchivo(String base64, String nombre, String mime) {
            try {
                byte[] datos = Base64.decode(base64, Base64.DEFAULT);
                Uri u = guardarEnDescargas(datos, nombre, mime);
                runOnUiThread(() -> avisoGuardado(u, nombre, mime));
            } catch (Exception e) {
                runOnUiThread(() -> Toast.makeText(MainActivity.this, "No se pudo guardar: " + e.getMessage(), Toast.LENGTH_LONG).show());
            }
        }
    }

    private Uri guardarEnDescargas(byte[] datos, String nombre, String mime) throws Exception {
        if (nombre == null || nombre.trim().isEmpty()) nombre = "archivo";
        nombre = nombre.replaceAll("[\\\\/:*?\"<>|]", "_");
        if (mime == null || mime.isEmpty()) {
            String ext = MimeTypeMap.getFileExtensionFromUrl(nombre.replace(' ', '_'));
            mime = ext != null ? MimeTypeMap.getSingleton().getMimeTypeFromExtension(ext.toLowerCase()) : null;
            if (mime == null) mime = "application/octet-stream";
        }
        ContentResolver cr = getContentResolver();
        ContentValues cv = new ContentValues();
        cv.put(MediaStore.MediaColumns.DISPLAY_NAME, nombre);
        cv.put(MediaStore.MediaColumns.MIME_TYPE, mime);
        cv.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/Plataforma de Montaje");
        Uri u = cr.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, cv);
        if (u == null) throw new Exception("sin acceso a Descargas");
        try (OutputStream os = cr.openOutputStream(u)) {
            if (os == null) throw new Exception("sin acceso a Descargas");
            os.write(datos);
        }
        return u;
    }

    private void avisoGuardado(Uri u, String nombre, String mime) {
        Toast.makeText(this, "Guardado en Descargas › Plataforma de Montaje:\n" + nombre, Toast.LENGTH_LONG).show();
        // PDF, imágenes, Excel y Word se abren con su app; el resto (IFC, CSV…) queda en Descargas
        String m = mime == null ? "" : mime;
        if (m.startsWith("image/") || m.equals("application/pdf") || m.contains("spreadsheet") || m.contains("excel") || m.contains("word")) {
            Intent i = new Intent(Intent.ACTION_VIEW);
            i.setDataAndType(u, m);
            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            try { startActivity(i); } catch (ActivityNotFoundException ignored) { }
        }
    }

    private void descargarUrl(String url, String ua, String disp, String mime) {
        Uri u = Uri.parse(url);
        String esq = u.getScheme() == null ? "" : u.getScheme();
        if (esq.equals("blob") || esq.equals("data")) {        // por si el script de descargas no alcanzó a correr
            web.evaluateJavascript("(function(){var a=document.createElement('a');a.href=" + jsTexto(url) + ";a.download='archivo';a.click();})();", null);
            return;
        }
        try {
            String nombre = URLUtil.guessFileName(url, disp, mime);
            DownloadManager.Request r = new DownloadManager.Request(u);
            r.setMimeType(mime);
            r.addRequestHeader("User-Agent", ua);
            String ck = CookieManager.getInstance().getCookie(url);
            if (ck != null) r.addRequestHeader("Cookie", ck);
            r.setTitle(nombre);
            r.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
            r.setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS, "Plataforma de Montaje/" + nombre);
            ((DownloadManager) getSystemService(Context.DOWNLOAD_SERVICE)).enqueue(r);
            Toast.makeText(this, "Descargando " + nombre + "…", Toast.LENGTH_SHORT).show();
        } catch (Exception e) {
            abrirFuera(u);
        }
    }

    private static String jsTexto(String s) {
        return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'";
    }

    private void abrirFuera(Uri u) {
        try {
            Intent i = "intent".equals(u.getScheme()) ? Intent.parseUri(u.toString(), Intent.URI_INTENT_SCHEME) : new Intent(Intent.ACTION_VIEW, u);
            i.addCategory(Intent.CATEGORY_BROWSABLE);
            startActivity(i);
        } catch (Exception e) {
            Toast.makeText(this, "No hay una app para abrir este enlace.", Toast.LENGTH_SHORT).show();
        }
    }

    // ------------------------------------------------------------------ selector de archivos y cámara
    private static boolean pideImagen(WebChromeClient.FileChooserParams p) {
        if (p == null) return false;
        for (String t : p.getAcceptTypes()) if (t != null && t.startsWith("image")) return true;
        return p.isCaptureEnabled();
    }

    private void abrirSelector() {
        WebChromeClient.FileChooserParams p = archivoParams;
        // tipos aceptados: los MIME se respetan; extensiones como .ifc no tienen MIME en Android, así que se muestra todo
        ArrayList<String> mimes = new ArrayList<>();
        boolean todo = false;
        if (p != null) for (String t : p.getAcceptTypes()) {
            if (t == null) continue;
            for (String x : t.split(",")) {
                x = x.trim().toLowerCase();
                if (x.isEmpty()) continue;
                if (x.contains("/")) mimes.add(x);
                else {
                    String m = MimeTypeMap.getSingleton().getMimeTypeFromExtension(x.replace(".", ""));
                    if (m != null) mimes.add(m); else todo = true;
                }
            }
        }
        Intent elegir = new Intent(Intent.ACTION_GET_CONTENT);
        elegir.addCategory(Intent.CATEGORY_OPENABLE);
        elegir.setType("*/*");
        if (!todo && !mimes.isEmpty()) elegir.putExtra(Intent.EXTRA_MIME_TYPES, mimes.toArray(new String[0]));
        if (p != null && p.getMode() == WebChromeClient.FileChooserParams.MODE_OPEN_MULTIPLE) elegir.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);

        ArrayList<Intent> extras = new ArrayList<>();
        fotoUri = null;
        if (pideImagen(p) && checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) {
            try {
                ContentValues cv = new ContentValues();
                cv.put(MediaStore.Images.Media.DISPLAY_NAME, "obra_" + System.currentTimeMillis() + ".jpg");
                cv.put(MediaStore.Images.Media.MIME_TYPE, "image/jpeg");
                cv.put(MediaStore.Images.Media.RELATIVE_PATH, Environment.DIRECTORY_PICTURES + "/Plataforma de Montaje");
                fotoUri = getContentResolver().insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, cv);
                if (fotoUri != null) {
                    Intent cam = new Intent(MediaStore.ACTION_IMAGE_CAPTURE);
                    cam.putExtra(MediaStore.EXTRA_OUTPUT, fotoUri);
                    cam.addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION);
                    extras.add(cam);
                }
            } catch (Exception ignored) { fotoUri = null; }
        }
        Intent sel = Intent.createChooser(elegir, "Elegir archivo");
        if (!extras.isEmpty()) sel.putExtra(Intent.EXTRA_INITIAL_INTENTS, extras.toArray(new Intent[0]));
        try {
            startActivityForResult(sel, REQ_ARCHIVO);
        } catch (ActivityNotFoundException e) {
            if (archivoCb != null) archivoCb.onReceiveValue(null);
            archivoCb = null;
        }
    }

    @Override
    protected void onActivityResult(int req, int res, Intent data) {
        super.onActivityResult(req, res, data);
        if (req != REQ_ARCHIVO || archivoCb == null) return;
        Uri[] r = null;
        if (res == RESULT_OK) {
            if (data != null && data.getClipData() != null) {
                int n = data.getClipData().getItemCount();
                r = new Uri[n];
                for (int i = 0; i < n; i++) r[i] = data.getClipData().getItemAt(i).getUri();
            } else if (data != null && data.getData() != null) {
                r = new Uri[]{data.getData()};
            } else if (fotoUri != null) {
                r = new Uri[]{fotoUri};                         // foto recién tomada con la cámara
            }
        } else if (fotoUri != null) {
            try { getContentResolver().delete(fotoUri, null, null); } catch (Exception ignored) { }
        }
        archivoCb.onReceiveValue(r);
        archivoCb = null;
        fotoUri = null;
    }

    @Override
    public void onRequestPermissionsResult(int req, String[] perms, int[] res) {
        super.onRequestPermissionsResult(req, perms, res);
        boolean ok = res.length > 0 && res[0] == PackageManager.PERMISSION_GRANTED;
        if (req == REQ_PERM_UBIC && ubicCb != null) {
            ubicCb.invoke(ubicOrigen, ok, false);
            ubicCb = null;
        } else if (req == REQ_PERM_CAMARA && archivoCb != null) {
            abrirSelector();                                     // con o sin cámara, se abre el selector
        }
    }

    // ------------------------------------------------------------------ botón Atrás
    @Override
    @SuppressWarnings("deprecation")
    public void onBackPressed() {
        if (!ventanas.isEmpty()) { cerrarVentana(ventanas.get(ventanas.size() - 1).w); return; }
        if (!enError && web.canGoBack()) { web.goBack(); return; }
        long ahora = System.currentTimeMillis();
        if (ahora - ultimoAtras < 2000) { super.onBackPressed(); return; }
        ultimoAtras = ahora;
        Toast.makeText(this, "Toca Atrás otra vez para salir", Toast.LENGTH_SHORT).show();
    }

    private int dp(int v) { return Math.round(v * getResources().getDisplayMetrics().density); }
}
