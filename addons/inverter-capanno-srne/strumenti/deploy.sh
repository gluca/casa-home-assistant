#!/bin/bash
# copia run.py + config.yaml dell'add-on su HA OS e aggiorna l'add-on locale
set -e
SRC=/root/work/inverter-capanno/addon/inverter_capanno_srne
G(){ timeout 590 ssh -n -o BatchMode=yes root@192.168.69.224 "qm guest exec 100 --timeout 580 -- $1" | python3 -I -c "import json,sys;d=json.load(sys.stdin);print(d.get('exitcode'),d.get('out-data','').strip()[-400:],d.get('err-data','').strip()[-400:])"; }
D=/mnt/data/supervisor/apps/local/inverter_capanno_srne; B=$(mktemp)
G "rm -f /tmp/run.b64" >/dev/null; base64 -w0 $SRC/run.py > $B
i=0; n=$(wc -c < $B); while [ $i -lt $n ]; do chunk=$(cut -c$((i+1))-$((i+2000)) $B); G "sh -c 'printf %s $chunk >> /tmp/run.b64'" >/dev/null; i=$((i+2000)); done
b=$(base64 -w0 $SRC/config.yaml); G "sh -c 'echo $b | base64 -d > $D/config.yaml && base64 -d /tmp/run.b64 > $D/run.py && rm /tmp/run.b64 && sha256sum $D/run.py'"; sha256sum $SRC/run.py; rm -f $B
G "docker exec hassio_cli ha store reload"; G "docker exec hassio_cli ha apps update local_inverter_capanno_srne"
EID=$(ha-api GET /api/config/config_entries/entry | python3 -I -c "import json,sys;print([e['entry_id'] for e in json.load(sys.stdin) if e['domain']=='hassio'][0])"); ha-api POST /api/config/config_entries/entry/$EID/reload >/dev/null; echo hassio ricaricato
