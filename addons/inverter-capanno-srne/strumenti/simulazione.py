import sys, socket, threading, struct, time, json, importlib.util
spec=importlib.util.spec_from_file_location("run","../run.py"); run=importlib.util.module_from_spec(spec); spec.loader.exec_module(run)
run.LISTEN_PORT=28899; run.OPTIONS_FILE="/nonexistent"
pubs=[]
def broker():
    s=socket.socket(); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); s.bind(('127.0.0.1',21883)); s.listen(1)
    c,_=s.accept(); c.recv(1024); c.sendall(b'\x20\x02\x00\x00'); buf=b''
    while True:
        d=c.recv(65536)
        if not d: break
        buf+=d
        while len(buf)>2:
            t=buf[0]; m=1; n=0; i=1
            while True:
                b=buf[i]; n+=(b&127)*m; m*=128; i+=1
                if not b&128: break
            if len(buf)<i+n: break
            body=buf[i:i+n]; buf=buf[i+n:]
            if t&0xF0==0x30:
                tl=struct.unpack('>H',body[:2])[0]; pubs.append((body[2:2+tl].decode(),body[2+tl:].decode()))
            elif t==0xC0: c.sendall(b'\xd0\x00')
threading.Thread(target=broker,daemon=True).start(); time.sleep(0.5)
run.mqtt_credentials=lambda:('127.0.0.1',21883,'u','p')
REG={}
for i,v in enumerate([45,255,169,0]): REG[0x100+i]=v
for i,v in enumerate([0,0,0,0,1]): REG[0x107+i]=v
REG[0x10E]=0
raw=bytes.fromhex('000500000e66093e0000138408fb00131385001100000169018600000000000d0164019701e40000'[:2*2*0x14])
for i in range(0x14): REG[0x210+i]=struct.unpack('>H',raw[2*i:2*i+2])[0]
for a in range(0x204,0x208): REG[a]=0
REG.update({0xF02D:12,0xF02E:30,0xF02F:0,0xF030:79,0xF038:0,0xF039:12345,0xF03A:0,0xF03B:23456})
def dongle(port):
    c=socket.create_connection(('127.0.0.1',port)); assert c.recv(64)==b'AT+DTUPN?\r\n'; c.sendall(b'AT+DTUPN:E60000TEST\r\n')
    while True:
        q=c.recv(64)
        if not q: return
        sl,fc,st,n=struct.unpack('>BBHH',q[:6]); assert fc==3, "SCRITTURA!"
        if any(a not in REG for a in range(st,st+n)): p=bytes([1,0x83,2])
        else: p=bytes([1,3,2*n])+b''.join(struct.pack('>H',REG[a]) for a in range(st,st+n))
        c.sendall(p+run.crc16(p))
threading.Thread(target=run.main,daemon=True).start(); time.sleep(1)
# connessione secondaria senza handshake
s2=socket.create_connection(('127.0.0.1',28899)); s2.recv(64); s2.close()
threading.Thread(target=dongle,args=(28899,),daemon=True).start(); time.sleep(6)
st=[p for t,p in pubs if t=='inverter_capanno/stato']; av=[p for t,p in pubs if t=='inverter_capanno/disponibile']
print('discovery:',len([1 for t,_ in pubs if t.startswith('homeassistant/')])); print('disp:',av); print(json.dumps(json.loads(st[-1]),ensure_ascii=False,indent=0))
