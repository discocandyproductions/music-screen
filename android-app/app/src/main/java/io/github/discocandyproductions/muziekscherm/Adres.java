package io.github.discocandyproductions.muziekscherm;

import java.net.URI;
import java.net.URISyntaxException;

/** Maakt van wat iemand intypt een volledig adres van Music Assistant. */
final class Adres {

    /** De poort die Music Assistant gebruikt als je zelf niets hebt veranderd. */
    private static final int STANDAARD_POORT = 8095;

    private Adres() {
    }

    /**
     * Geeft bijvoorbeeld "http://192.168.1.10:8095" voor "192.168.1.10".
     *
     * @return het volledige adres, of null als de invoer niet klopt
     */
    static String maakVolledig(String invoer) {
        String tekst = invoer.trim();
        if (tekst.isEmpty()) return null;

        // Op een tv is typen lastig, dus http:// en de poort mag je weglaten
        if (!tekst.contains("://")) tekst = "http://" + tekst;

        try {
            URI adres = new URI(tekst);
            String soort = adres.getScheme().toLowerCase(java.util.Locale.ROOT);
            boolean isHttps = soort.equals("https");

            // Alleen webadressen, dus geen bestanden of andere apps
            if (!isHttps && !soort.equals("http")) return null;
            if (adres.getHost() == null) return null;

            if (adres.getPort() != -1) {
                return soort + "://" + adres.getHost() + ":" + adres.getPort();
            }
            // Een https-adres loopt via een eigen domein, en dat gebruikt de gewone webpoort
            if (isHttps) return soort + "://" + adres.getHost();
            return soort + "://" + adres.getHost() + ":" + STANDAARD_POORT;
        } catch (URISyntaxException fout) {
            return null;
        }
    }
}
