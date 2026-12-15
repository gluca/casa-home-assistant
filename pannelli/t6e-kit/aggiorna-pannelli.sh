#!/usr/bin/env bash
# Controlla (e, con --installa, aggiorna) le app dei pannelli T6E via ADB.
# Uso (Git Bash sul PC):
#   ./aggiorna-pannelli.sh                 # solo controllo, non cambia nulla
#   ./aggiorna-pannelli.sh --installa      # scarica, verifica la firma e installa con adb install -r
#   PANNELLI="192.168.69.6:5555" ./aggiorna-pannelli.sh
#
# Fonti: release stabili GitHub (endpoint /releases/latest, niente beta).
# Ogni APK scaricato viene installato SOLO se il certificato di firma coincide con quello atteso:
# così un aggiornamento non può mai sostituire l'app con una firmata da altri.
# Google WebView NON è gestita: 138.x è l'ultima che gira su Android 8.1 (139+ richiede Android 10).
set -u
export MSYS_NO_PATHCONV=1
ADB="${ADB:-C:/Users/gianluca/AppData/Local/Android/Sdk/platform-tools/adb.exe}"
BT="${BT:-C:/Users/gianluca/AppData/Local/Android/Sdk/build-tools/36.1.0}"
export JAVA_HOME="${JAVA_HOME:-C:/Program Files/Android/Android Studio/jbr}"
PANNELLI="${PANNELLI:-192.168.69.6:5555 192.168.69.19:5555}"
INSTALLA=0; [ "${1:-}" = "--installa" ] && INSTALLA=1
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

# pacchetto | repo GitHub | regex asset | SHA-256 certificato atteso
APPS=(
  "io.homeassistant.companion.android|home-assistant/android|^app-full-release\.apk$|11194ba809b42ddf0e1a7dec6842a59c7ff1119c5482e95febffd5c6014daa5a"
  "io.homeassistant.companion.android.minimal|home-assistant/android|^app-minimal-release\.apk$|11194ba809b42ddf0e1a7dec6842a59c7ff1119c5482e95febffd5c6014daa5a"
  "com.seaky.nspanelpro.tools|seaky/nspanel_pro_tools_apk|t6e-system\.apk$|2d370c21f5dfd553d2a796314b70925fb38adeef90864c920bbbbb12887d3522"
)

latest() { # repo regex -> "tag url"
  curl -fsSL "https://api.github.com/repos/$1/releases/latest" | python -I -c '
import json,re,sys
d=json.load(sys.stdin); rx=re.compile(sys.argv[1])
u=[a["browser_download_url"] for a in d.get("assets",[]) if rx.search(a["name"])]
print(d.get("tag_name",""), u[0] if u else "")' "$2" | tr -d '\r'
}
norm() { echo "$1" | sed -E 's/^v//; s/-(full|minimal|t6e-system)$//I'; }

for app in "${APPS[@]}"; do
  IFS='|' read -r PKG REPO RX CERT <<<"$app"
  read -r TAG URL < <(latest "$REPO" "$RX")
  echo "== $PKG  ultima release: ${TAG:-?} ${URL:-(nessun APK adatto in questa release: non si aggiorna)}"
  APK=""
  for S in $PANNELLI; do
    "$ADB" connect "$S" >/dev/null 2>&1
    CUR=$("$ADB" -s "$S" shell "dumpsys package $PKG | grep -m1 versionName" 2>/dev/null | tr -d '\r' | sed 's/.*versionName=//')
    if [ -z "$CUR" ]; then echo "   $S: non installata"; continue; fi
    if [ -z "$URL" ] || [ "$(norm "$CUR")" = "$(norm "$TAG")" ]; then
      echo "   $S: $CUR  (aggiornata)"; continue
    fi
    echo "   $S: $CUR  -> disponibile $TAG"
    [ $INSTALLA -eq 1 ] || continue
    if [ -z "$APK" ]; then
      APK="$TMP/$PKG.apk"; curl -fsSL -o "$APK" "$URL" || { echo "   download fallito"; APK=""; continue; }
      GOT=$("$BT/apksigner.bat" verify --print-certs "$APK" 2>/dev/null | grep -m1 'Signer #1 certificate SHA-256' | awk '{print $NF}')
      if [ "$GOT" != "$CERT" ]; then echo "   FIRMA DIVERSA ($GOT): non installo"; rm -f "$APK"; APK=""; continue; fi
    fi
    "$ADB" -s "$S" install -r "$APK" && echo "   $S: installata $TAG"
  done
done
