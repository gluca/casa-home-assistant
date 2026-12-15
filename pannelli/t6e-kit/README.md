# Kit pannelli T6E: preparare un pannello come Gioele o Gianluca

Pannello: T6E 4" 480x480, Rockchip RK3326/PX30, Android 8.1 (SDK 27), firmware T6E_3.0.6,
build userdebug (quindi `adb root` funziona). Elenco dei file, versioni e firme: `MANIFEST.txt`.
Checksum: `SHA256SUMS.txt` (verifica con `sha256sum -c SHA256SUMS.txt`).

Risultato finale: Home Assistant Companion a tutto schermo con Google WebView 138, NSPanel Pro Tools
(sensore di prossimità, schermo, MQTT verso HA), launcher minimale `l.l`, SSH spento in modo
permanente, ADB su TCP 5555 persistente, app Tuya e app inutili disattivate.

## In breve: cosa installare e cosa configurare

Un pannello T6E nuovo diventa come quelli di Gioele e Gianluca con questi passaggi, in ordine.
I comandi esatti sono nelle sezioni numerate più sotto.

**APK da installare** (tutti in `apk/`)

| # | APK | Versione | Serve a | Obbligatorio |
|---|---|---|---|---|
| 1 | `google-webview-138.0.7204.180-arm64-armv7.apk` | Google WebView 138.0.7204.180 | motore web per la plancia di HA | sì |
| 2 | `ha-companion-2026.11.1-full.apk` | HA Companion 2026.11.1 full | l'app Home Assistant | sì |
| 3 | `launcher-l.l-1.5.apk` | launcher l.l 1.5 | Home minimale al posto di quella Tuya | sì |
| 4 | `nspanel-pro-tools-2.3.3-t6e-system.apk` | NSPanel Pro Tools 2.3.3 t6e-system | prossimità, schermo, avvio di HA, MQTT | sì (non aggiornare) |
| 5 | `autostart-2.2.apk` | Auto Start 2.2 | riapre HA al boot | solo se HA va in crash al primo avvio |
| – | `ha-companion-2026.11.1-minimal.apk` | HA Companion 2026.11.1 minimal | alternativa senza avviso Google Play | no, non usata |
| – | `google-webview-115.0.5790.166-arm64-armv7.apk` | Google WebView 115 | solo riserva | no |

**Configurazioni, in ordine**

1. Collegare il pannello via USB, attivare ADB su rete (porta 5555) e collegarlo al Wi-Fi di casa.
2. Installare gli APK 1-4 (e 5 se serve).
3. Sbloccare la WebView Google: disattivare verity, copiare `sistema/WebViewOverlay.apk` in `/vendor/overlay/`.
4. Spegnere SSH per sempre: sostituire `/system/bin/start-ssh` con `sistema/start-ssh.stub` (l'originale resta come `.orig`).
5. Rendere ADB su TCP 5555 permanente (`persist.adb.tcp.port`), riavviare e attivare la WebView 138.
6. Impostare `l.l` come Home e disattivare app Tuya, demo, test di fabbrica, browser, musica, galleria, video, explorer.
7. Configurare NSPanel Pro Tools dal modello `config/nspanel-prefs-template.xml` (nome pannello, MQTT su 192.168.69.98:1883 con utente `iot-user`, barra di navigazione con swipe dal basso).
8. Inserire **a mano sul pannello** la password MQTT in NSPanelTools.
9. Aprire HA, fare il login e scegliere la plancia del pannello.
10. Dare il microfono a Companion e impostarlo come assistente predefinito (wake word lasciata spenta).
11. Facoltativo: Auto Start con 40 s di ritardo, se HA non parte da solo dopo un riavvio.

**Cosa è verificato e cosa no**

- Verificato sui pannelli di Gioele e Gianluca (14-15/12/2026): tutti gli APK del kit coincidono byte per byte con
  quelli installati; i passi 2-6 e 10 sono stati eseguiti con questi stessi comandi e controllati dopo il riavvio
  (WebView 138 attiva, porta 22 chiusa, ADB su 5555 dopo il boot); MQTT connesso con `iot-user` su entrambi;
  HA riparte da solo dopo il riavvio (su Gianluca grazie ad Auto Start).
- Verificato su Silvana: overlay WebView, stub SSH, launcher e disattivazione Tuya.
- **Da verificare:** la procedura completa non è mai stata provata da zero su un pannello nuovo; il passo 7 con il
  file modello (sui pannelli esistenti le impostazioni sono state copiate da Gioele, non dal modello); lo swipe dal
  basso per la barra di navigazione sul touch reale; il crash di Companion al primo avvio visto solo su Gianluca.

## Dove sono i binari
Gli APK vanno in `apk/`, salvati con **Git LFS** perché due superano i 100 MB (in tutto circa 540 MB).
Per scaricarli serve Git LFS (`git lfs install` una volta, poi `git clone` o `git lfs pull`). Da GitHub
web si scaricano anche uno per uno con il pulsante di download del file.
Una copia completa del kit è anche sul PC in `C:\Users\gianluca\claude-work\pannelli-t6e-kit`.
Verifica dopo il download: `sha256sum -c SHA256SUMS.txt`.

Comandi da Git Bash sul PC. Variabili usate sotto:

```bash
export MSYS_NO_PATHCONV=1
ADB="C:/Users/gianluca/AppData/Local/Android/Sdk/platform-tools/adb.exe"
K=C:/Users/gianluca/claude-work/pannelli-t6e-kit
S=192.168.69.X:5555        # IP del pannello nuovo
```

## 0. Primo collegamento
Pannello nuovo: collegarlo via USB, attivare ADB su rete e collegarlo al Wi-Fi.
```bash
"$ADB" tcpip 5555          # via USB; poi:
"$ADB" connect $S
"$ADB" -s $S root; sleep 4; "$ADB" connect $S
```

## 1. App
```bash
"$ADB" -s $S install -r $K/apk/google-webview-138.0.7204.180-arm64-armv7.apk
"$ADB" -s $S install -r $K/apk/ha-companion-2026.11.1-full.apk
"$ADB" -s $S install -r $K/apk/launcher-l.l-1.5.apk
"$ADB" -s $S install -r $K/apk/nspanel-pro-tools-2.3.3-t6e-system.apk
# solo se HA va in crash al primo avvio dopo il boot (successo sul pannello Gianluca):
"$ADB" -s $S install -r $K/apk/autostart-2.2.apk
```

## 2. Modifiche di sistema (overlay WebView + SSH spento + ADB persistente)
```bash
"$ADB" -s $S disable-verity && "$ADB" -s $S reboot      # una volta sola, poi riconnettersi e rifare adb root
"$ADB" -s $S remount
"$ADB" -s $S push $K/sistema/WebViewOverlay.apk /vendor/overlay/WebViewOverlay.apk
"$ADB" -s $S shell 'chmod 644 /vendor/overlay/WebViewOverlay.apk
  [ -f /system/bin/start-ssh.orig ] || cp -p /system/bin/start-ssh /system/bin/start-ssh.orig'
"$ADB" -s $S push $K/sistema/start-ssh.stub /system/bin/start-ssh
"$ADB" -s $S shell 'chmod 755 /system/bin/start-ssh; setprop persist.adb.tcp.port 5555; sync'
"$ADB" -s $S reboot
```
Dopo il riavvio (`adb connect`, `adb root`):
```bash
"$ADB" -s $S shell 'cmd overlay list | grep webviewoverlay
  cmd webviewupdate set-webview-implementation com.google.android.webview
  dumpsys webviewupdate | grep "Current WebView"     # deve dire 138.0.7204.180
  getprop init.svc.sshd                              # stopped
  grep -c ":0016 " /proc/net/tcp6                    # 0 = porta 22 chiusa'
```

## 3. Pulizia app e Home
```bash
"$ADB" -s $S shell 'cmd package set-home-activity l.l/l.l
  for p in com.smartpad.fourinchneeu.smart com.tuya.iotgateway.launcher com.android.gl2jni com.smatek.test \
           acr.browser.barebones com.android.music com.android.gallery3d android.rk.RockVideoPlayer com.android.rk; do
    pm disable-user --user 0 $p; done
  am force-stop l.l'
# eventuali residui da firmware vecchi: AnyWebView, Xposed Installer, Aptoide
for p in com.thinkdifferent.anywebview de.robv.android.xposed.installer cm.aptoide.pt; do "$ADB" -s $S uninstall $p; done
```
Riattivare un'app: `pm enable <pacchetto>`.

## 4. NSPanel Pro Tools
Modello: `config/nspanel-prefs-template.xml`. Sostituire `NOMEPANNELLO` (es. `nspCucina`), poi:
```bash
sed "s/NOMEPANNELLO/nspCucina/g" $K/config/nspanel-prefs-template.xml > /tmp/nsp.xml
F=/data/data/com.seaky.nspanelpro.tools/shared_prefs
"$ADB" -s $S shell "am force-stop com.seaky.nspanelpro.tools; mkdir -p $F"
"$ADB" -s $S push /tmp/nsp.xml $F/com.seaky.nspanelpro.tools_preferences.xml
"$ADB" -s $S shell 'A=/data/data/com.seaky.nspanelpro.tools; U=$(stat -c %u $A)
  chown -R $U:$U $A/shared_prefs; chmod 771 $A/shared_prefs; chmod 660 $A/shared_prefs/*.xml; restorecon -R $A
  am start -n com.seaky.nspanelpro.tools/.ui.LaunchApp'
```
**Password MQTT:** va inserita a mano nell'app NSPanelTools sul pannello (utente `iot-user`).

## 5. Home Assistant e Assist
- Aprire HA sul pannello, fare il login (utente dedicato al pannello), impostare la plancia.
- Microfono e assistente predefinito:
```bash
"$ADB" -s $S shell 'pm grant io.homeassistant.companion.android android.permission.RECORD_AUDIO
  settings put secure voice_interaction_service io.homeassistant.companion.android/.assist.service.AssistVoiceInteractionService
  settings put secure assistant io.homeassistant.companion.android/.assist.service.AssistVoiceInteractionService'
```
- Solo se serve Auto Start: aprirla, scegliere Home Assistant, ritardo 40 s.

## Annullare le modifiche di sistema
```bash
"$ADB" -s $S root; "$ADB" -s $S remount
"$ADB" -s $S shell 'rm /vendor/overlay/WebViewOverlay.apk; mv /system/bin/start-ssh.orig /system/bin/start-ssh'
"$ADB" -s $S enable-verity; "$ADB" -s $S reboot
```

## Ricostruire l'overlay
```bash
BT=C:/Users/gianluca/AppData/Local/Android/Sdk/build-tools/36.1.0
export JAVA_HOME="C:/Program Files/Android/Android Studio/jbr"
"$ADB" -s $S pull /system/framework/framework-res.apk framework-res.apk
cd $K/sistema/webview-overlay-src
$BT/aapt2.exe compile --dir res -o res.zip
$BT/aapt2.exe link -o unsigned.apk --manifest AndroidManifest.xml -I framework-res.apk res.zip
$BT/zipalign.exe -f 4 unsigned.apk aligned.apk
"$JAVA_HOME/bin/keytool.exe" -genkeypair -keystore k.jks -alias o -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=webview-overlay"
$BT/apksigner.bat sign --ks k.jks --out WebViewOverlay.apk aligned.apk
```

## Tenere aggiornate le app: `aggiorna-pannelli.sh`
```bash
./aggiorna-pannelli.sh               # solo controllo: confronta le versioni sui pannelli con l'ultima release GitHub
./aggiorna-pannelli.sh --installa    # scarica, controlla la firma e installa con adb install -r
```
Gestisce HA Companion (full e minimal) e NSPanel Pro Tools (solo build `t6e-system`, niente beta).
Installa solo se il certificato di firma è quello atteso. Google WebView è esclusa: la 138 è l'ultima
per Android 8.1. Pannelli predefiniti: .6 e .19 (cambiarli con `PANNELLI="ip:5555 ..."`).

Alternativa sul pannello: **Obtainium** (open source, 1.7.5, minSdk 26, quindi compatibile).
Controlla le release GitHub da solo, ma su Android 8.1 senza Shizuku ogni installazione chiede una
conferma sullo schermo, e NSPanel Tools (firma di sistema) va filtrato sull'asset `t6e-system`.
Per pannelli a muro lo script via ADB è più comodo: niente tocchi sullo schermo.

## Note hardware
- IO1 = gpio114 (GPIO3_C2), IO2 = gpio115 (GPIO3_C3): uscite ~3 V, pochi mA (serve modulo relè o transistor).
  `echo 114 > /sys/class/gpio/export; echo out > /sys/class/gpio/gpio114/direction; echo 1 > /sys/class/gpio/gpio114/value` (root).
- Zigbee: modulo Tuya TYZS13 (EFR32MG13P) su `/dev/ttyS5` 115200. Gioele: protocollo seriale Tuya;
  Gianluca e Silvana: EZSP 7 / EmberZNet 6.5 (compatibile ZHA).
- Uscire da HA: `navigation-bar-on-gesture` di NSPanel Tools (swipe dal basso), da verificare sul touch reale.
