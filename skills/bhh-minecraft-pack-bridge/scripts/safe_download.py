"""User-authorized HTTPS ZIP download, bounded and pinned to a vetted public IP.
No redirects, credentials, cookies, proxies or execution. Does not bypass providers.
"""
import hashlib
import http.client
import ipaddress
import queue
import re
import socket
import ssl
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit

MAX_DOWNLOAD = 128 * 1024 * 1024
TOTAL_TIMEOUT = 60
ZIP_SIGNATURE = b"PK\x03\x04"
TYPES = {"application/zip", "application/x-zip-compressed", "application/octet-stream"}
DENIED_HOSTS = ("terabox.com", "teraboxapp.com", "teraboxapp.net", "teraboxlink.com",
                "1024terabox.com", "1024tera.com", "4funbox.com", "mirrobox.com", "nephobox.com")
HOST = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+", re.I)

def public_ip(value):
    try:
        ip = ipaddress.ip_address(value)
    except ValueError:
        raise ValueError("invalid resolved IP") from None
    if (not ip.is_global or ip.is_multicast or ip.is_reserved or ip.is_loopback or
        ip.is_link_local or ip.is_private or ip.is_unspecified):
        raise ValueError("download host must resolve only to ordinary public IP addresses")
    if isinstance(ip, ipaddress.IPv6Address) and (
        ip.ipv4_mapped or ip.sixtofour or ip.teredo or ip in ipaddress.IPv6Network("64:ff9b::/96")
        or ip in ipaddress.IPv6Network("64:ff9b:1::/48")):
        raise ValueError("IPv6 translation/tunnel address is not supported")
    return ip

def parse_url(raw):
    if not isinstance(raw,str) or not 1 <= len(raw) <= 8192 or not raw.isascii() or any(ord(c)<=32 or ord(c)==127 for c in raw) or "\\" in raw:
        raise ValueError("invalid HTTPS URL; use an encoded direct link")
    try:
        u = urlsplit(raw)
        host = u.hostname
        port = u.port
    except ValueError:
        raise ValueError("invalid HTTPS URL") from None
    if (u.scheme != "https" or not host or u.username is not None or u.password is not None
        or "#" in raw or port not in (None,443) or "%" in host):
        raise ValueError("HTTPS only, port 443, no embedded credentials or fragment")
    if host == "localhost" or host.endswith((".localhost",".local",".internal",".home.arpa")):
        raise ValueError("local hostnames are not permitted")
    if any(host==x or host.endswith("."+x) for x in DENIED_HOSTS):
        raise ValueError("provider share/download page unsupported; download through an authorized client and use local ZIP")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        if not HOST.fullmatch(host) or len(host)>253 or re.fullmatch(r"[0-9.]+",host):
            raise ValueError("host must be a public DNS name or IP")
    else:
        public_ip(host)
    return host, (u.path or "/") + ("?"+u.query if u.query else "")

def resolve_public(host, timeout=10):
    try:
        return [public_ip(host)]
    except ValueError:
        # Literal unsafe IPs have already been rejected by parse_url.
        pass
    q=queue.Queue(maxsize=1)
    def work():
        try:
            q.put(socket.getaddrinfo(host,443,type=socket.SOCK_STREAM,proto=socket.IPPROTO_TCP))
        except OSError:
            q.put(None)
    threading.Thread(target=work,daemon=True).start()
    try:
        rows=q.get(timeout=timeout)
    except queue.Empty:
        raise ValueError("download DNS lookup timed out") from None
    if not rows:
        raise ValueError("download DNS lookup failed")
    ips=[]
    for family,_,_,_,address in rows:
        if family not in (socket.AF_INET,socket.AF_INET6):
            raise ValueError("unsupported address family")
        ip=public_ip(address[0])
        if ip not in ips: ips.append(ip)
    if not ips: raise ValueError("no eligible public IP")
    return ips

class PinnedHTTPS(http.client.HTTPSConnection):
    """Connect to the validated IP without resolving host a second time; verify TLS for host."""
    def __init__(self,host,ip,deadline):
        super().__init__(host,443,timeout=10,context=ssl.create_default_context())
        self.ip=public_ip(str(ip))
        self.deadline=deadline
        self.lock=threading.Lock()
        self.expired=False
        self.timer=threading.Timer(max(0,deadline-time.monotonic()),self.abort)
        self.timer.daemon=True
        self.timer.start()

    def abort(self):
        with self.lock:
            self.expired=True
            s=self.sock
            if s:
                try:s.shutdown(socket.SHUT_RDWR)
                except OSError:pass
                s.close()

    def connect(self):
        family=socket.AF_INET6 if self.ip.version==6 else socket.AF_INET
        raw=socket.socket(family,socket.SOCK_STREAM, socket.IPPROTO_TCP)
        with self.lock:
            if self.expired:
                raw.close();raise TimeoutError
            self.sock=raw
        raw.settimeout(max(.01,min(10,self.deadline-time.monotonic())))
        address=(str(self.ip),443,0,0) if self.ip.version==6 else (str(self.ip),443)
        raw.connect(address)
        with self.lock:
            if self.expired:raise TimeoutError
            # No connect-time lookup or proxy; TLS hostname is the original host.
            self.sock=self._context.wrap_socket(raw,server_hostname=self.host,do_handshake_on_connect=False)
        self.sock.do_handshake()

    def close(self):
        # http.client may call close() when a response uses Connection: close,
        # while the response file object still owns the socket. Keep an independent raw
        # reference for watchdog shutdown until caller finishes reading.
        super().close()

def _header_list(response,key):
    return response.headers.get_all(key,[])

def stream_zip(response,path,max_bytes,deadline):
    if response.status!=200:
        if 300<=response.status<400:raise ValueError("redirect rejected; provide direct authorized HTTPS ZIP URL or local file")
        raise ValueError(f"download rejected: HTTP {response.status}")
    ct=_header_list(response,"Content-Type")
    if len(ct)!=1 or ct[0].split(";",1)[0].strip().lower() not in TYPES:
        raise ValueError("download is not a supported ZIP content type")
    enc=_header_list(response,"Content-Encoding")
    if enc and [x.strip().lower() for x in enc]!=["identity"]:
        raise ValueError("encoded HTTP body rejected")
    cl=_header_list(response,"Content-Length")
    te=_header_list(response,"Transfer-Encoding")
    if te and ([x.strip().lower() for x in te]!=["chunked"] or cl):
        raise ValueError("ambiguous/unsupported transfer framing")
    expected=None
    if cl:
        if len(cl)!=1 or not re.fullmatch(r"[0-9]{1,12}",cl[0].strip()):
            raise ValueError("invalid content length")
        expected=int(cl[0])
        if expected>max_bytes or expected<4:raise ValueError("download exceeds size limit or is too small")
    path=Path(path)
    created=False
    digest=hashlib.sha256(); size=0
    try:
        with path.open("xb") as f:
            created=True
            while True:
                if time.monotonic()>=deadline:raise ValueError("download deadline exceeded")
                data=response.read(min(64*1024,max_bytes-size+1))
                if not data:break
                if size==0 and not data.startswith(ZIP_SIGNATURE):raise ValueError("response is not a ZIP archive")
                size+=len(data)
                if size>max_bytes:raise ValueError("download exceeds size limit")
                f.write(data);digest.update(data)
            if size<4 or (expected is not None and expected!=size):raise ValueError("truncated/empty download")
        return {"bytes":size,"sha256":digest.hexdigest()}
    except Exception:
        if created:path.unlink(missing_ok=True)
        raise

def download(url,path,authorized=False,*,max_bytes=MAX_DOWNLOAD,timeout=TOTAL_TIMEOUT,
             resolver=resolve_public,connect=PinnedHTTPS):
    if authorized is not True:raise ValueError("explicit download authorization required")
    if type(max_bytes) is not int or not 4<=max_bytes<=MAX_DOWNLOAD:
        raise ValueError("invalid download size limit")
    if type(timeout) not in (int,float) or not 0<timeout<=TOTAL_TIMEOUT:
        raise ValueError("invalid download timeout")
    host,target=parse_url(url)
    deadline=time.monotonic()+timeout
    conn=None; response=None
    try:
        ips=resolver(host,min(10,timeout))
        if not ips:raise ValueError("no public download IP")
        # Validate all DNS results before any connection to reject mixed public/private DNS.
        ips=[public_ip(str(ip)) for ip in ips]
        if time.monotonic()>=deadline:raise ValueError("download deadline exceeded")
        conn=connect(host,ips[0],deadline)
        conn.request("GET",target,headers={"Accept":"application/zip, application/octet-stream","Accept-Encoding":"identity","Connection":"close","User-Agent":"BHH-Pack-Bridge/1.1"})
        # Keep a watchdog reference before getresponse() may detach the socket.
        sock=conn.sock
        if sock is not None:
            def interrupt():
                try:sock.shutdown(socket.SHUT_RDWR)
                except OSError:pass
                sock.close()
            watcher=threading.Timer(max(0,deadline-time.monotonic()),interrupt);watcher.daemon=True;watcher.start()
        else:watcher=None
        try:
            response=conn.getresponse()
            return stream_zip(response,path,max_bytes,deadline)
        finally:
            if watcher:watcher.cancel()
    except (OSError,http.client.HTTPException,ssl.SSLError,TimeoutError) as exc:
        # Do not stringify network exceptions: they may contain a signed URL/query.
        raise ValueError("HTTPS download failed or timed out; use authorized local ZIP") from None
    finally:
        if response:response.close()
        if conn:
            conn.timer.cancel()
            conn.close()

