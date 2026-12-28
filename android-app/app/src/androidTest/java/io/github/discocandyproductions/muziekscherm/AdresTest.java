package io.github.discocandyproductions.muziekscherm;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;

import org.junit.Test;

public class AdresTest {

    @Test
    public void vultAanWatOntbreekt() {
        assertEquals("http://192.168.1.10:8095", Adres.maakVolledig(" 192.168.1.10 "));
        assertEquals("http://192.168.1.10:9000", Adres.maakVolledig("192.168.1.10:9000"));
        assertEquals("http://muziek.local:8095", Adres.maakVolledig("HTTP://muziek.local/screen"));
        assertEquals("https://muziek.voorbeeld.nl", Adres.maakVolledig("https://muziek.voorbeeld.nl"));
    }

    @Test
    public void weigertWatGeenWebadresIs() {
        assertNull(Adres.maakVolledig(""));
        assertNull(Adres.maakVolledig("dit is niets"));
        assertNull(Adres.maakVolledig("file:///sdcard/geheim"));
        assertNull(Adres.maakVolledig("javascript://alert"));
    }
}
