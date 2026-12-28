package io.github.discocandyproductions.muziekscherm;

import android.content.Context;
import android.net.nsd.NsdManager;
import android.net.nsd.NsdServiceInfo;
import android.os.Handler;
import android.os.Looper;

import java.net.Inet4Address;
import java.nio.charset.StandardCharsets;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;
import java.util.Queue;

/**
 * Zoekt Music Assistant in het thuisnetwerk.
 *
 * Music Assistant maakt zichzelf bekend in het netwerk. Daardoor hoeft niemand een adres in te
 * typen, en dat scheelt vooral op een tv veel werk.
 */
final class ServerZoeker {

    interface Luisteraar {
        /** Wordt aangeroepen op de hoofdthread, met minstens een adres. */
        void gevonden(List<String> adressen);
    }

    private static final String SOORT = "_mass._tcp.";

    /** Even wachten na de eerste vondst, voor het geval er nog een tweede server is. */
    private static final long WACHT_OP_MEER = 1500;

    private static final long WACHT_BIJ_FOUT = 1000;

    private final NsdManager netwerk;
    private final Luisteraar luisteraar;
    private final Handler hoofdthread = new Handler(Looper.getMainLooper());

    private final List<String> adressen = new ArrayList<>();
    private final Queue<NsdServiceInfo> wachtrij = new ArrayDeque<>();

    private NsdManager.DiscoveryListener zoekopdracht;
    private boolean isBezig;

    ServerZoeker(Context context, Luisteraar luisteraar) {
        this.netwerk = (NsdManager) context.getSystemService(Context.NSD_SERVICE);
        this.luisteraar = luisteraar;
    }

    void start() {
        stop();
        if (netwerk == null) return;

        zoekopdracht = new Zoekopdracht();
        netwerk.discoverServices(SOORT, NsdManager.PROTOCOL_DNS_SD, zoekopdracht);
    }

    void stop() {
        hoofdthread.removeCallbacksAndMessages(null);
        adressen.clear();
        wachtrij.clear();
        isBezig = false;

        if (zoekopdracht == null) return;
        try {
            netwerk.stopServiceDiscovery(zoekopdracht);
        } catch (IllegalArgumentException fout) {
            // Het zoeken was nooit echt gestart, dus er valt niets te stoppen
        }
        zoekopdracht = null;
    }

    /** Vraagt het adres op van de volgende server. Android kan er maar een tegelijk aan. */
    @SuppressWarnings("deprecation")
    private void vraagVolgendeOp() {
        if (isBezig || wachtrij.isEmpty()) return;
        isBezig = true;

        NsdServiceInfo server = wachtrij.remove();
        NsdManager.DiscoveryListener dezeOpdracht = zoekopdracht;

        netwerk.resolveService(server, new NsdManager.ResolveListener() {
            @Override
            public void onServiceResolved(NsdServiceInfo gegevens) {
                String adres = leesAdres(gegevens);
                hoofdthread.post(() -> {
                    if (dezeOpdracht != zoekopdracht) return;
                    isBezig = false;
                    bewaar(adres);
                    vraagVolgendeOp();
                });
            }

            @Override
            public void onResolveFailed(NsdServiceInfo gegevens, int foutcode) {
                // Meestal is Android nog even bezig. Later nog eens proberen is dan genoeg.
                hoofdthread.postDelayed(() -> {
                    if (dezeOpdracht != zoekopdracht) return;
                    isBezig = false;
                    wachtrij.add(server);
                    vraagVolgendeOp();
                }, WACHT_BIJ_FOUT);
            }
        });
    }

    private void bewaar(String adres) {
        if (adres == null || adressen.contains(adres)) return;
        adressen.add(adres);

        hoofdthread.removeCallbacks(meldResultaat);
        hoofdthread.postDelayed(meldResultaat, WACHT_OP_MEER);
    }

    private final Runnable meldResultaat = new Runnable() {
        @Override
        public void run() {
            luisteraar.gevonden(new ArrayList<>(adressen));
        }
    };

    @SuppressWarnings("deprecation")
    private static String leesAdres(NsdServiceInfo gegevens) {
        byte[] eigenAdres = gegevens.getAttributes().get("base_url");
        String opgegeven = eigenAdres == null ? "" : new String(eigenAdres, StandardCharsets.UTF_8);

        // Met https moet de naam kloppen met het certificaat, dus dan telt het opgegeven adres
        if (opgegeven.startsWith("https://")) return Adres.maakVolledig(opgegeven);

        if (gegevens.getHost() instanceof Inet4Address) {
            return "http://" + gegevens.getHost().getHostAddress() + ":" + gegevens.getPort();
        }

        // Soms geeft Android alleen een IPv6-adres. Het opgegeven adres is dan betrouwbaarder.
        return Adres.maakVolledig(opgegeven);
    }

    private final class Zoekopdracht implements NsdManager.DiscoveryListener {

        @Override
        public void onServiceFound(NsdServiceInfo server) {
            hoofdthread.post(() -> {
                if (this != zoekopdracht) return;
                wachtrij.add(server);
                vraagVolgendeOp();
            });
        }

        @Override
        public void onStartDiscoveryFailed(String soort, int foutcode) {
            hoofdthread.postDelayed(() -> {
                if (this == zoekopdracht) start();
            }, WACHT_BIJ_FOUT);
        }

        @Override
        public void onDiscoveryStarted(String soort) {
        }

        @Override
        public void onServiceLost(NsdServiceInfo server) {
        }

        @Override
        public void onDiscoveryStopped(String soort) {
        }

        @Override
        public void onStopDiscoveryFailed(String soort, int foutcode) {
        }
    }
}
