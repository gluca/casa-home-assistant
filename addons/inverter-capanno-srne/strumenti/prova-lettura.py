#!/usr/bin/env python3
"""Prova di sola lettura: emula il cloud, AT+DTUPN?, poi Modbus FC03 (solo lettura)."""
import socket, struct, time, sys, threading
PORT=18899; END=time.time()+float(sys.argv[1] if len(sys.argv)>1 else 600)
def crc(d):
    c=0xFFFF
    for b in d:
        c^=b
        for _ in range(8): c=(c>>1)^0xA001 if c&1 else c>>1
    return struct.pack('<H',c)
def fc03(start,n,slave=1):
    p=struct.pack('>BBHH',slave,3,start,n); return p+crc(p)   # SOLO funzione 03
def log(*a): print(time.strftime('%H:%M:%S'),*a,flush=True)
def rx(c,t=3.0):
    c.settimeout(t); buf=b''
    try:
        while True:
            d=c.recv(1024)
            if not d: break
            buf+=d
            c.settimeout(0.4)
    except socket.timeout: pass
    return buf
def regs(buf,n):
    if len(buf)>=5+2*n and buf[1]==3 and buf[2]==2*n and crc(buf[:3+2*n])==buf[3+2*n:5+2*n]:
        return list(struct.unpack('>%dH'%n,buf[3:3+2*n]))
    return None
def s16(v): return v-65536 if v>32767 else v
def handle(c,a):
    log('connessione da',a)
    first=rx(c,2.0); log('dati spontanei:',first.hex() if first else '-', repr(first[:80]))
    c.sendall(b'AT+DTUPN?\r\n'); r=rx(c,3.0); log('risposta AT+DTUPN?:',repr(r[:120]))
    if not r and not first: log('nessuna risposta, chiudo (porta secondaria?)'); c.close(); return
    for i in range(6):
        if time.time()>END: break
        c.sendall(fc03(0x100,0x12)); b=rx(c); v=regs(b,0x12); log('0x100 raw',b.hex())
        if v: log(f"SOC {v[0]}%  Vbatt {v[1]/10}V  Ibatt {s16(v[2])/10}A  Tbatt {s16(v[3])/10}C  PV {v[7]/10}V {v[8]/10}A {v[9]}W  stato carica {v[0xB]}  P carica {v[0xE]}W")
        time.sleep(1)
        c.sendall(fc03(0x210,0x14)); b=rx(c); v=regs(b,0x14); log('0x210 raw',b.hex())
        if v: log(f"stato {v[0]}  rete {v[3]/10}V {v[5]/100}Hz  uscita {v[6]/10}V {v[8]/100}Hz  carico {v[0xB]}W {v[0xC]}VA {v[0xF]}%  T DC {s16(v[0x10])/10} T AC {s16(v[0x11])/10} T trasf {s16(v[0x12])/10} T amb {s16(v[0x13])/10}")
        time.sleep(1)
        c.sendall(fc03(0xF02F,2)); b=rx(c); v=regs(b,2); log('0xF02F raw',b.hex())
        if v: log(f"PV oggi {v[0]/10}kWh  carico oggi {v[1]/10}kWh")
        time.sleep(5)
    log('fine letture, chiudo'); c.close()
s=socket.socket(); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); s.bind(('0.0.0.0',PORT)); s.listen(4); s.settimeout(5)
log('in ascolto su',PORT)
while time.time()<END:
    try: c,a=s.accept()
    except socket.timeout: continue
    threading.Thread(target=handle,args=(c,a),daemon=True).start()
log('timeout prova')
