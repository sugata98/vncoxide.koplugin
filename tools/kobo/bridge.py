"""Kobo Articles home-only discovery and TCP relay. No dependency downloads."""
import asyncio as A, hmac, os, socket, subprocess, time, pathlib, ipaddress, contextlib
ROOT=pathlib.Path(__file__).resolve().parent
PORT=5901
INSIDE=15901
NET=ipaddress.ip_network('192.168.1.0/24')
def log(*a): print(time.strftime('%Y-%m-%d %H:%M:%S'),*a,flush=True)
def get(*cmd):
    return subprocess.check_output(cmd,stderr=subprocess.DEVNULL,timeout=3,text=True).strip()
def home():
    try:
        ip=get('/usr/sbin/ipconfig','getifaddr','en0')
        if ipaddress.ip_address(ip) not in NET: return
        gw=get('/usr/sbin/ipconfig','getoption','en0','router')
        if gw!='192.168.1.1': return
        if ' at '+gateway+' on en0 ' in get('/usr/sbin/arp','-n',gw): return ip
    except (ValueError,OSError,subprocess.SubprocessError): pass

class Pair(A.DatagramProtocol):
    def __init__(self,ip):
        self.ip=ip
        self.grants={}
        self.live=set()
        self.enabled=True
    def connection_made(self,transport): self.udp=transport
    def datagram_received(self,data,peer):
        if not self.enabled or len(data)!=53 or ipaddress.ip_address(peer[0]) not in NET: return
        q=data[:21]
        if q[:4]!=b'KAR1' or q[4:5] not in (b'M',b'B',b'C'):return
        if not hmac.compare_digest(hmac.digest(secret,q,'sha256'),data[21:]):return
        now=time.monotonic()
        self.grants[peer[0]]=now+30
        reply=b'KOK1'+q[4:]+socket.inet_aton(self.ip)
        self.udp.sendto(reply+hmac.digest(secret,reply,'sha256'),peer)
        log('paired lookup', {77:'mDNS',66:'broadcast',67:'cached'}[q[4]],peer[0],self.ip)
    async def client(self,reader,writer):
        src=writer.get_extra_info('peername')[0]
        if not self.enabled or self.grants.get(src,0)<time.monotonic():
            writer.close()
            return
        self.live.add(writer)
        async def copy(r,w):
            while True:
                buf=await r.read(65536)
                if not buf: return
                w.write(buf)
                await w.drain()
        back=None
        jobs=[]
        try:
            upstream,back=await A.wait_for(A.open_connection('127.0.0.1',INSIDE),4)
            log('VNC connected',src)
            jobs=[A.create_task(copy(reader,back)),A.create_task(copy(upstream,writer))]
            await A.wait(jobs,return_when=A.FIRST_COMPLETED)
        except (OSError,A.TimeoutError): log('local browser unavailable')
        finally:
            for task in jobs:task.cancel()
            await A.gather(*jobs,return_exceptions=True)
            if back: back.close()
            writer.close()
            self.live.discard(writer)
    async def run(self):
        loop=A.get_running_loop()
        # Bind UDP to the Wi-Fi interface so directed broadcasts arrive.
        sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        sock.setsockopt(socket.IPPROTO_IP,25,socket.if_nametoindex('en0')) # Darwin IP_BOUND_IF
        sock.bind(('',PORT))
        sock.setblocking(False)
        udp,_=await loop.create_datagram_endpoint(lambda:self,sock=sock)
        try:
            async with await A.start_server(self.client,self.ip,PORT) as server:
                log('listening',self.ip,PORT)
                while True:
                    await A.sleep(5)
                    if await loop.run_in_executor(None,home)!=self.ip: break
        finally:
            self.enabled=False
            udp.close()
            for w in self.live:w.close()
            log('unbound',self.ip)

async def main():
    loop=A.get_running_loop()
    while True:
        ip=await loop.run_in_executor(None,home)
        if ip:
            try: await Pair(ip).run()
            except OSError as e: log('bind failed',e)
        await A.sleep(2 if ip else 8)
if __name__=='__main__':
    gateway=(ROOT/'gateway').read_text().strip()
    secret=(ROOT/'pair.key').read_bytes()
    assert len(secret)==32
    A.run(main())
