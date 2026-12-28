package io.github.discocandyproductions.muziekscherm;

import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

import android.content.Context;
import android.net.nsd.NsdManager;
import android.net.nsd.NsdServiceInfo;

import androidx.test.platform.app.InstrumentationRegistry;

import org.junit.Test;

import java.util.List;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.TimeUnit;

public class ServerZoekerTest {

    /** Meldt een nep Music Assistant aan in het netwerk en kijkt of de app hem vindt. */
    @Test
    public void vindtMusicAssistantInHetNetwerk() throws Exception {
        Context context = InstrumentationRegistry.getInstrumentation().getTargetContext();
        NsdManager netwerk = (NsdManager) context.getSystemService(Context.NSD_SERVICE);

        NsdServiceInfo server = new NsdServiceInfo();
        server.setServiceName("proefserver");
        server.setServiceType("_mass._tcp.");
        server.setPort(8095);
        server.setAttribute("base_url", "http://192.168.1.10:8095");

        NsdManager.RegistrationListener aanmelding = new Aanmelding();
        netwerk.registerService(server, NsdManager.PROTOCOL_DNS_SD, aanmelding);

        BlockingQueue<List<String>> resultaat = new ArrayBlockingQueue<>(5);
        ServerZoeker zoeker = new ServerZoeker(context, resultaat::offer);
        InstrumentationRegistry.getInstrumentation().runOnMainSync(zoeker::start);

        List<String> adressen = resultaat.poll(40, TimeUnit.SECONDS);
        InstrumentationRegistry.getInstrumentation().runOnMainSync(zoeker::stop);
        netwerk.unregisterService(aanmelding);

        assertNotNull("Niets gevonden", adressen);
        assertTrue(adressen.toString(), adressen.get(0).matches("http://[0-9.]+:8095"));
    }

    private static final class Aanmelding implements NsdManager.RegistrationListener {
        @Override
        public void onRegistrationFailed(NsdServiceInfo server, int foutcode) {
        }

        @Override
        public void onUnregistrationFailed(NsdServiceInfo server, int foutcode) {
        }

        @Override
        public void onServiceRegistered(NsdServiceInfo server) {
        }

        @Override
        public void onServiceUnregistered(NsdServiceInfo server) {
        }
    }
}
