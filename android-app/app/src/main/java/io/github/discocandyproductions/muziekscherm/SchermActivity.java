package io.github.discocandyproductions.muziekscherm;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.EditText;
import android.widget.TextView;
import android.widget.Toast;

import java.util.List;

/**
 * Het enige scherm van de app: de pagina van de plugin, schermvullend.
 *
 * Alles wat je ziet komt van de plugin in Music Assistant. De app regelt alleen wat een browser
 * niet kan: het scherm aan houden en Music Assistant zelf vinden.
 */
public final class SchermActivity extends Activity {

    private static final String INSTELLINGEN = "muziekscherm";
    private static final String BEWAARD_ADRES = "adres";
    private static final String BEWAARDE_CODE = "code";
    private static final String PAGINA = "/screen";

    private static final long OPNIEUW_PROBEREN_NA = 10_000;
    private static final long NIETS_GEVONDEN_NA = 8_000;

    private final Handler wekker = new Handler(Looper.getMainLooper());

    private SharedPreferences instellingen;
    private ServerZoeker zoeker;

    /** Null als Android geen browser heeft, of als die net is vastgelopen. */
    private WebView pagina;
    private View melding;
    private TextView meldingTitel;
    private TextView meldingUitleg;

    /** Het adres dat nu wordt getoond of geprobeerd. Null zolang er nog geen is. */
    private String adres;
    private boolean ladenMislukt;

    /** Waar als de plugin nu om de geheime code vraagt, in plaats van de muziek te tonen. */
    private boolean codeGevraagd;
    private AlertDialog venster;

    @Override
    protected void onCreate(Bundle bewaard) {
        super.onCreate(bewaard);

        // Hier draait het om: zolang de app open is, gaat het scherm niet uit
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);

        try {
            setContentView(R.layout.scherm);
        } catch (RuntimeException fout) {
            // De app leent de browser van Android zelf, en die kan ontbreken of uitgeschakeld zijn
            toonGeenBrowser();
            return;
        }

        pagina = findViewById(R.id.pagina);
        melding = findViewById(R.id.melding);
        meldingTitel = findViewById(R.id.melding_titel);
        meldingUitleg = findViewById(R.id.melding_uitleg);

        findViewById(R.id.knop_zoeken).setOnClickListener(knop -> zoekOpnieuw());
        findViewById(R.id.knop_adres).setOnClickListener(knop -> vraagAdres());

        instellingen = getSharedPreferences(INSTELLINGEN, MODE_PRIVATE);
        zoeker = new ServerZoeker(this, this::kiesServer);
        stelPaginaIn();
    }

    @Override
    protected void onStart() {
        super.onStart();
        if (pagina == null) return;
        pagina.onResume();

        adres = instellingen.getString(BEWAARD_ADRES, null);
        if (adres == null) {
            zoekOpnieuw();
        } else {
            open(adres);
        }
    }

    @Override
    protected void onStop() {
        // Op de achtergrond hoeft er niets te draaien. Bij terugkomst laadt de pagina opnieuw.
        if (pagina != null) {
            stopAlles();
            pagina.stopLoading();
            pagina.loadUrl("about:blank");
            pagina.onPause();
        }
        super.onStop();
    }

    @Override
    protected void onDestroy() {
        if (pagina != null) pagina.destroy();
        super.onDestroy();
    }

    private void stopAlles() {
        wekker.removeCallbacksAndMessages(null);
        zoeker.stop();
        sluitVenster();
    }

    @Override
    public void onWindowFocusChanged(boolean heeftFocus) {
        super.onWindowFocusChanged(heeftFocus);
        // Na een venster of melding komen de balken terug, dus dan opnieuw verbergen
        if (heeftFocus) verbergBalken();
    }

    /** De terugknop opent een klein menu. Zo sluit je de app nooit per ongeluk. */
    @Override
    public void onBackPressed() {
        if (pagina == null) {
            finish();
            return;
        }

        String[] keuzes = {
                getString(R.string.knop_zoeken),
                getString(R.string.knop_adres),
                getString(R.string.knop_sluiten),
        };

        toonVenster(new AlertDialog.Builder(this)
                .setItems(keuzes, (scherm, nummer) -> {
                    if (nummer == 0) zoekOpnieuw();
                    if (nummer == 1) vraagAdres();
                    if (nummer == 2) finish();
                }));
    }


    // ---------- Music Assistant vinden ----------

    private void zoekOpnieuw() {
        wekker.removeCallbacksAndMessages(null);
        adres = null;
        pagina.stopLoading();
        toonMelding(R.string.zoeken_titel, getString(R.string.zoeken_uitleg));

        zoeker.start();

        // Het zoeken gaat gewoon door. Dit is alleen een tip voor wie zit te wachten.
        wekker.postDelayed(
                () -> toonMelding(R.string.niets_titel, getString(R.string.niets_uitleg)),
                NIETS_GEVONDEN_NA);
    }

    private void kiesServer(List<String> adressen) {
        // Het adres dat we al proberen bestaat nog. Dan is de server waarschijnlijk aan het starten.
        if (adres != null && adressen.contains(adres)) return;

        if (adressen.size() == 1) {
            bewaarEnOpen(adressen.get(0));
            return;
        }

        String[] keuzes = adressen.toArray(new String[0]);
        toonVenster(new AlertDialog.Builder(this)
                .setTitle(R.string.kies_server)
                .setItems(keuzes, (scherm, nummer) -> bewaarEnOpen(keuzes[nummer])));
    }

    private void vraagAdres() {
        EditText invoer = new EditText(this);
        invoer.setHint(R.string.adres_voorbeeld);
        invoer.setSingleLine();
        invoer.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        if (adres != null) invoer.setText(adres);

        toonVenster(new AlertDialog.Builder(this)
                .setTitle(R.string.knop_adres)
                .setView(invoer)
                .setNegativeButton(R.string.knop_annuleren, null)
                .setPositiveButton(R.string.knop_ok, (scherm, knop) -> {
                    String nieuwAdres = Adres.maakVolledig(invoer.getText().toString());
                    if (nieuwAdres == null) {
                        Toast.makeText(this, R.string.adres_fout, Toast.LENGTH_LONG).show();
                    } else {
                        bewaarEnOpen(nieuwAdres);
                    }
                }));
    }


    // ---------- De pagina tonen ----------

    private void bewaarEnOpen(String nieuwAdres) {
        instellingen.edit().putString(BEWAARD_ADRES, nieuwAdres).apply();
        open(nieuwAdres);
    }

    private void open(String nieuwAdres) {
        wekker.removeCallbacksAndMessages(null);
        zoeker.stop();

        adres = nieuwAdres;
        toonMelding(R.string.verbinden_titel, adres);
        laadPagina();
    }

    private void laadPagina() {
        ladenMislukt = false;

        Uri.Builder volledig = Uri.parse(adres + PAGINA).buildUpon();
        String code = instellingen.getString(BEWAARDE_CODE, null);
        if (code != null) volledig.appendQueryParameter("code", code);
        pagina.loadUrl(volledig.build().toString());
    }

    private void meldMislukt(int titel, int uitleg) {
        // Een pagina kan meer fouten tegelijk geven. Een keer melden is genoeg.
        if (ladenMislukt || adres == null) return;
        ladenMislukt = true;
        toonMelding(titel, getString(uitleg, adres));

        // Misschien heeft de server een nieuw adres gekregen, dus zoek intussen ook
        zoeker.start();
        wekker.postDelayed(this::laadPagina, OPNIEUW_PROBEREN_NA);
    }

    // De pagina bestaat uit JavaScript en komt altijd van de eigen Music Assistant
    @SuppressLint("SetJavaScriptEnabled")
    private void stelPaginaIn() {
        pagina.setBackgroundColor(getColor(R.color.achtergrond));
        pagina.setVerticalScrollBarEnabled(false);
        pagina.setHorizontalScrollBarEnabled(false);

        WebSettings opties = pagina.getSettings();
        opties.setJavaScriptEnabled(true);
        opties.setMediaPlaybackRequiresUserGesture(false);
        opties.setAllowFileAccess(false);
        opties.setAllowContentAccess(false);

        // De pagina rekent zelf uit hoe groot letters moeten zijn. Een grotere letter in Android
        // zou titels en songtekst over elkaar heen laten vallen.
        opties.setTextZoom(100);

        pagina.setWebViewClient(new Paginabewaker());
    }

    private final class Paginabewaker extends WebViewClient {

        @Override
        public void onPageStarted(WebView scherm, String url, Bitmap pictogram) {
            codeGevraagd = false;
        }

        @Override
        public void onPageFinished(WebView scherm, String url) {
            // Bij een fout meldt Android ook "klaar". Dan moet de uitleg blijven staan.
            if (ladenMislukt || adres == null || !url.startsWith(adres)) return;
            zoeker.stop();

            // Een code die werkt bewaren, dan hoef je hem maar een keer in te vullen
            String code = Uri.parse(url).getQueryParameter("code");
            if (!codeGevraagd && code != null) {
                instellingen.edit().putString(BEWAARDE_CODE, code).apply();
            }
            toonPagina();
        }

        @Override
        public void onReceivedError(WebView scherm, WebResourceRequest verzoek, WebResourceError fout) {
            if (verzoek.isForMainFrame()) {
                meldMislukt(R.string.onbereikbaar_titel, R.string.onbereikbaar_uitleg);
            }
        }

        @Override
        public void onReceivedHttpError(
                WebView scherm, WebResourceRequest verzoek, WebResourceResponse antwoord) {
            if (!verzoek.isForMainFrame()) return;

            // 401 betekent: vul de code in. De plugin stuurt daar zelf een scherm voor mee.
            if (antwoord.getStatusCode() == 401) {
                codeGevraagd = true;
                return;
            }

            // 404 betekent: Music Assistant is er wel, maar kent deze pagina niet
            if (antwoord.getStatusCode() == 404) {
                meldMislukt(R.string.plugin_titel, R.string.plugin_uitleg);
            } else {
                meldMislukt(R.string.onbereikbaar_titel, R.string.onbereikbaar_uitleg);
            }
        }

        @Override
        public boolean shouldOverrideUrlLoading(WebView scherm, WebResourceRequest verzoek) {
            // Dit scherm toont alleen de muziekpagina en gaat nooit naar een andere website
            return adres == null || !verzoek.getUrl().toString().startsWith(adres + PAGINA);
        }

        @Override
        public boolean onRenderProcessGone(WebView scherm, RenderProcessGoneDetail reden) {
            // Een oude tablet kan te weinig geheugen hebben. Begin dan opnieuw in plaats van te
            // stoppen, want bij een scherm aan de muur is er niemand om de app weer te openen.
            stopAlles();
            ((ViewGroup) scherm.getParent()).removeView(scherm);
            scherm.destroy();
            pagina = null;
            recreate();
            return true;
        }
    }


    // ---------- Wat er in beeld staat ----------

    private void toonPagina() {
        melding.setVisibility(View.GONE);
        pagina.setVisibility(View.VISIBLE);
        pagina.requestFocus();
    }

    private void toonMelding(int titel, String uitleg) {
        meldingTitel.setText(titel);
        meldingUitleg.setText(uitleg);

        // Alleen bij het verschijnen de knop kiezen, anders springt de afstandsbediening steeds terug
        if (melding.getVisibility() != View.VISIBLE) {
            melding.setVisibility(View.VISIBLE);
            findViewById(R.id.knop_zoeken).requestFocus();
        }
        pagina.setVisibility(View.INVISIBLE);
    }

    private void toonGeenBrowser() {
        TextView uitleg = new TextView(this);
        uitleg.setText(R.string.geen_browser);
        uitleg.setTextSize(20);
        uitleg.setGravity(Gravity.CENTER);
        uitleg.setPadding(64, 64, 64, 64);
        setContentView(uitleg);
    }

    private void toonVenster(AlertDialog.Builder nieuwVenster) {
        sluitVenster();
        venster = nieuwVenster.show();
    }

    private void sluitVenster() {
        if (venster != null) venster.dismiss();
        venster = null;
    }

    @SuppressWarnings("deprecation")
    private void verbergBalken() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            WindowInsetsController balken = getWindow().getInsetsController();
            if (balken == null) return;
            balken.setSystemBarsBehavior(
                    WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
            balken.hide(WindowInsets.Type.systemBars());
            return;
        }

        // Android 10 en ouder kent alleen deze manier
        getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_FULLSCREEN
                        | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                        | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                        | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
    }
}
