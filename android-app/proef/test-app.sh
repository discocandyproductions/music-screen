#!/usr/bin/env bash
# Probeert de app op een nagebootst apparaat, met een echte Music Assistant erachter.
# Gebruik: test-app.sh <naam> <poort van Music Assistant>
set -euo pipefail

NAAM="$1"
POORT="$2"
APP=io.github.discocandyproductions.muziekscherm
RESULTAAT="resultaat/$NAAM"
mkdir -p "$RESULTAAT"

# Altijd de foutmeldingen bewaren, juist als er iets misgaat
bewaar_fouten() {
  adb logcat -d -b crash > "$RESULTAAT/crash.txt" || true
  head -60 "$RESULTAAT/crash.txt"
}
trap bewaar_fouten EXIT

foto() {
  adb exec-out screencap -p > "$RESULTAAT/$1.png"
}

zet_adres() {
  # Zo'n proefversie laat toe dat we het bewaarde adres van buitenaf invullen
  adb shell am force-stop "$APP"
  echo "<?xml version='1.0' encoding='utf-8'?><map><string name=\"adres\">$1</string></map>" \
    | adb shell "run-as $APP sh -c 'mkdir -p shared_prefs; cat > shared_prefs/muziekscherm.xml'"
}

start_app() {
  # Eerst wakker maken en ontgrendelen. De app houdt een scherm aan, maar zet het niet aan.
  adb shell input keyevent KEYCODE_WAKEUP
  adb shell wm dismiss-keyguard
  adb shell am start -W -n "$APP/.SchermActivity" > /dev/null
}

scherm() {
  adb shell dumpsys power | grep -oE 'mWakefulness=[A-Za-z]+' | head -1
}


# 1. Zoeken in het netwerk en adressen controleren
adb install -r -t android-app/app/build/outputs/apk/debug/app-debug.apk
adb install -r -t android-app/app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk
adb shell am instrument -w "$APP.test/androidx.test.runner.AndroidJUnitRunner" \
  | tee "$RESULTAAT/tests.txt"
grep -q '^OK (' "$RESULTAAT/tests.txt"

# 2. Zonder Music Assistant in het netwerk
adb shell settings put system screen_off_timeout 15000
adb shell svc power stayon false
# Android legt bij schermvullend eerst zelf iets uit, en die uitleg ligt over de app heen
adb shell settings put secure immersive_mode_confirmations confirmed
start_app
sleep 12
foto 1-niets-gevonden

# 3. Muziek in beeld
zet_adres "http://10.0.2.2:$POORT"
start_app
echo "bij start:  $(scherm)" | tee "$RESULTAAT/scherm.txt"
sleep 20
foto 2-muziek
adb shell dumpsys package com.google.android.webview com.android.webview \
  | grep versionName > "$RESULTAAT/webview.txt" || true

# 4. Blijft het scherm aan? De tijd is 15 seconden, dus na 45 seconden weten we het zeker.
sleep 45
foto 3-na-45-seconden
echo "app open:   $(scherm)" | tee -a "$RESULTAAT/scherm.txt"

# 5. Het terugmenu
adb shell input keyevent KEYCODE_BACK
sleep 2
foto 4-terugmenu
adb shell input keyevent KEYCODE_BACK

# 6. De controle: zonder de app hoort het scherm wel uit te gaan
adb shell input keyevent KEYCODE_HOME
sleep 45
echo "app dicht:  $(scherm)" | tee -a "$RESULTAAT/scherm.txt"
adb shell input keyevent KEYCODE_WAKEUP

# 7. Een server die niet antwoordt, en een server zonder de plugin
zet_adres "http://10.0.2.2:9"
start_app
sleep 6
foto 5-onbereikbaar
zet_adres "http://10.0.2.2:8000"
start_app
sleep 6
foto 6-geen-plugin

# 8. Met de geheime code aan. De proefserver zet hem aan zodra dit bestand bestaat.
rm -f code.txt
touch code.txt
for _ in $(seq 30); do [ -s code.txt ] && break; sleep 1; done
sleep 5
zet_adres "http://10.0.2.2:$POORT"
start_app
sleep 8
foto 7-code-gevraagd

# Zoek het invulvak op het scherm en tik erop, zoals iemand dat ook zou doen. Android ziet pas wat
# er in een webpagina staat nadat we er een keer naar hebben gevraagd, dus een paar keer proberen.
VAK=""
for _ in 1 2 3 4 5; do
  adb shell uiautomator dump /sdcard/beeld.xml > /dev/null || true
  adb shell cat /sdcard/beeld.xml > "$RESULTAAT/beeld.xml" || true
  VAK=$(grep -oE '<node[^>]*class="android.widget.EditText"[^>]*>' "$RESULTAAT/beeld.xml" \
    | grep -oE 'bounds="[^"]*"' | grep -oE '[0-9]+' | tr '\n' ' ' || true)
  [ -n "$VAK" ] && break
  sleep 3
done
echo "invulvak:   ${VAK:-niet gevonden}"
if [ -z "$VAK" ]; then
  grep -oE '(text|class|content-desc|visible-to-user)="[^"]+"' "$RESULTAAT/beeld.xml" | head -40
  tail -5 resultaat/server.log
  exit 1
fi
read -r LINKS BOVEN RECHTS ONDER <<< "$VAK"
adb shell input tap $(((LINKS + RECHTS) / 2)) $(((BOVEN + ONDER) / 2))
sleep 2
adb shell input text "$(cat code.txt)"
adb shell input keyevent KEYCODE_ENTER
sleep 12
foto 8-code-ingevuld

# De app hoort de code te bewaren, zodat je hem maar een keer hoeft in te vullen
adb shell run-as "$APP" cat shared_prefs/muziekscherm.xml | tee "$RESULTAAT/bewaard.txt"
grep -q 'name="code"' "$RESULTAAT/bewaard.txt"
adb shell am force-stop "$APP"
start_app
sleep 12
foto 9-opnieuw-geopend

grep -q 'app open:   mWakefulness=Awake' "$RESULTAAT/scherm.txt"

# Een app die crasht en vanzelf herstart kan er op de beelden goed uitzien
if adb logcat -d -b crash | grep -q "Process: $APP"; then
  echo "De app is gecrasht"
  exit 1
fi
