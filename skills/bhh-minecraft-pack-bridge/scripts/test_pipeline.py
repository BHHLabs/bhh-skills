import argparse
import email.message
import io
import ipaddress
import json
from pathlib import Path
import socket
import tempfile
import time
import unittest
from unittest.mock import patch
import zipfile

import pack_bridge as bridge
from pipeline import process,draft_mappings
from safe_download import download,parse_url,public_ip,stream_zip,resolve_public,MAX_DOWNLOAD
from test_pack_bridge import data,png,path

class Response:
    def __init__(self,body,status=200,headers=None):
        self.status=status;self.body=io.BytesIO(body);self.headers=email.message.Message()
        for k,v in (headers if headers is not None else [("Content-Type","application/zip")]):
            self.headers[k]=v
    def read(self,n):return self.body.read(n)
    def close(self):pass

class Timer:
    def cancel(self):pass

class FakeConnection:
    def __init__(self,response):
        self.response=response;self.timer=Timer();self.sock=None;self.requests=[]
    def request(self,*args,**kwargs):self.requests.append((args,kwargs))
    def getresponse(self):return self.response
    def close(self):pass

class DownloadTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name);self.out=self.root/"pack.zip"
    def tearDown(self):self.t.cleanup()
    def test_url_rejects(self):
        bad=["http://example.com/p.zip","https://u:p@example.com/p.zip","https://example.com:444/p.zip",
             "https://127.0.0.1/p.zip","https://10.0.0.1/p.zip","https://169.254.169.254/p.zip",
             "https://100.64.0.1/p.zip","https://[::1]/p.zip","https://[::ffff:8.8.8.8]/p.zip",
             "https://[64:ff9b::a00:1]/p.zip","https://localhost/p.zip","https://x.local/p.zip",
             "https://example.com/p.zip#x","https://example.com/a b.zip","https://example.com\\a.zip",
             "https://foo.terabox.com/share","https://1024terabox.com/s/a","https://127.1/p.zip",
             "https://example.com\n/p.zip"]
        for url in bad:
            with self.subTest(url=url):self.assertRaises(ValueError,parse_url,url)
    def test_public_ip_rejects_nonpublic(self):
        for ip in ["192.168.0.1","172.16.0.1","0.0.0.0","224.0.0.1","::","fc00::1","fe80::1","2002:0808:0808::1"]:
            with self.subTest(ip=ip):self.assertRaises(ValueError,public_ip,ip)
    def test_url_success(self):
        self.assertEqual(parse_url("https://example.com/p.zip?token=signed"),("example.com","/p.zip?token=signed"))
    def test_mixed_dns_rejected_before_connection(self):
        def connect(*a):self.fail("connection not allowed")
        with self.assertRaises(ValueError):
            download("https://example.com/pack.zip",self.out,True,resolver=lambda *a:["8.8.8.8","127.0.0.1"],connect=connect)
    def test_dns_timeout(self):
        import queue
        with patch("safe_download.queue.Queue.get",side_effect=queue.Empty):
            with patch("safe_download.socket.getaddrinfo",return_value=[]):
                self.assertRaisesRegex(ValueError,"timed out",resolve_public,"example.com",.01)
    def test_dns_numeric_pin(self):
        conn=FakeConnection(Response(b"PK\x03\x04data"))
        def connector(host,ip,deadline):
            self.assertEqual(host,"example.com");self.assertEqual(ip,ipaddress.ip_address("8.8.8.8"))
            self.assertGreater(deadline,time.monotonic());return conn
        r=download("https://example.com/pack.zip?token=secret",self.out,True,resolver=lambda *a:["8.8.8.8"],connect=connector)
        self.assertEqual(r["bytes"],8);self.assertNotIn("secret",json.dumps(r))
        self.assertEqual(self.out.read_bytes(),b"PK\x03\x04data")
        self.assertEqual(len(conn.requests),1)
    def test_no_auth_no_network(self):
        def resolver(*a):self.fail("network not permitted")
        self.assertRaises(ValueError,download,"https://example.com/pack.zip",self.out,False,resolver=resolver)
    def test_redirect_no_follow(self):
        c=FakeConnection(Response(b"",302,[("Location","https://127.0.0.1/private")]))
        self.assertRaisesRegex(ValueError,"redirect rejected",download,"https://example.com/p",self.out,True,resolver=lambda *a:["8.8.8.8"],connect=lambda *a:c)
        self.assertEqual(len(c.requests),1);self.assertFalse(self.out.exists())
    def test_html_bad_type_signature(self):
        for resp in [Response(b"<html>",headers=[("Content-Type","text/html")]),Response(b"<html>")]:
            self.assertRaises(ValueError,stream_zip,resp,self.out,1024,time.monotonic()+5)
            self.assertFalse(self.out.exists())
    def test_content_length_bounds(self):
        for headers in [[("Content-Type","application/zip"),("Content-Length","999999")],
                        [("Content-Type","application/zip"),("Content-Length","8"),("Content-Length","8")],
                        [("Content-Type","application/zip"),("Content-Length","8"),("Transfer-Encoding","chunked")],
                        [("Content-Type","application/zip"),("Content-Encoding","gzip")]]:
            self.assertRaises(ValueError,stream_zip,Response(b"PK\x03\x04data",headers=headers),self.out,1024,time.monotonic()+5)
            self.assertFalse(self.out.exists())
    def test_stream_over_limit(self):
        self.assertRaisesRegex(ValueError,"size limit",stream_zip,Response(b"PK\x03\x04x"*100),self.out,12,time.monotonic()+5)
        self.assertFalse(self.out.exists())
    def test_truncated(self):
        self.assertRaisesRegex(ValueError,"truncated",stream_zip,Response(b"PK\x03\x04data",headers=[("Content-Type","application/zip"),("Content-Length","12")]),self.out,1024,time.monotonic()+5)
        self.assertFalse(self.out.exists())
    def test_deadline(self):
        self.assertRaisesRegex(ValueError,"deadline",stream_zip,Response(b"PK\x03\x04x"),self.out,1024,time.monotonic()-1)
        self.assertFalse(self.out.exists())
    def test_no_overwrite(self):
        self.out.write_bytes(b"keep")
        self.assertRaises(FileExistsError,stream_zip,Response(b"PK\x03\x04data"),self.out,1024,time.monotonic()+5)
        self.assertEqual(self.out.read_bytes(),b"keep")
    def test_sanitized_network_exception(self):
        class Broken(FakeConnection):
            def request(self,*a,**kw):raise OSError("https://example.com/pack?token=secret")
        with self.assertRaises(ValueError) as e:
            download("https://example.com/p?token=secret",self.out,True,resolver=lambda *a:["8.8.8.8"],connect=lambda *a:Broken(None))
        self.assertNotIn("secret",str(e.exception))
    def test_limit_invalid(self):
        for n in [0,MAX_DOWNLOAD+1,True]:
            self.assertRaises(ValueError,download,"https://example.com/p",self.out,True,max_bytes=n)

class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name);self.src=self.root/"source.zip"
        self.out=self.root/"result";self.spec=self.root/"spec.json"
        self.spec.write_bytes(bridge.dump(data()))
        self.items="assets/example/items/token.json";self.model="assets/example/models/item/token.json"
        self.files={"pack.mcmeta":b'{"pack":{"pack_format":46,"description":"fixture"}}',path:png(),
                    self.items:b'{"model":{"type":"minecraft:model","model":"example:item/token"}}',
                    self.model:b'{"parent":"minecraft:item/generated","textures":{"layer0":"example:item/token"}}',
                    "assets/example/sounds/no_audio_export.ogg":b"fictional",
                    "bhh-pack-bridge.spec.json":bridge.dump(data())}
        self.write(self.files)
    def tearDown(self):self.t.cleanup()
    def write(self,files):
        with zipfile.ZipFile(self.src,"w") as z:
            for n,v in files.items():z.writestr(n,v)
    def args(self,**kw):
        return argparse.Namespace(**{"source":str(self.src),"spec":None,"url_stdin":False,"authorized_download":False,"out":self.out,**kw})
    def test_draft_only_even_embedded_spec(self):
        r=process(self.args(),bridge);d=r["draft"]["candidates"][0]
        self.assertEqual(d["model"],"example:token");self.assertEqual(d["texture"],path)
        self.assertIsNone(d["java_item"]);self.assertIsNone(d["bedrock_identifier"])
        self.assertFalse(d["mapping_confirmed"]);self.assertEqual(r["result"]["count"],0)
        self.assertTrue((self.out/"mapping-draft.json").is_file())
        self.assertFalse((self.out/"pack.mcpack").exists())
    def test_local_full_export(self):
        r=process(self.args(spec=self.spec),bridge)
        self.assertEqual(r["result"]["status"],"exported_static_2d")
        self.assertTrue(r["result"]["verify"]["ok"])
        with zipfile.ZipFile(self.out/"pack.mcpack") as z:
            self.assertFalse(any(x.endswith(".ogg") for x in z.namelist()))
    def test_mock_download_full_export(self):
        def downloader(url,p,auth):
            self.assertTrue(auth);self.assertEqual(url,"https://example.com/pack.zip?secret=abc")
            p.write_bytes(self.src.read_bytes())
            return {"bytes":p.stat().st_size,"sha256":"fixture"}
        r=process(self.args(source="https://example.com/pack.zip?secret=abc",spec=self.spec,authorized_download=True),bridge,downloader=downloader)
        self.assertEqual(r["result"]["count"],1)
        self.assertNotIn("secret",json.dumps(r));self.assertTrue((self.out/"pack.mcpack").exists())
    def test_no_output_invalid_archive(self):
        self.write({"../x":b"bad"})
        self.assertRaises(ValueError,process,self.args(),bridge)
        self.assertFalse(self.out.exists())
    def test_complex_not_drafted(self):
        self.files[self.model]=b'{"parent":"minecraft:item/generated","textures":{"layer0":"example:item/token"},"elements":[]}'
        self.write(self.files)
        with bridge.Pack(self.src) as p:
            d=draft_mappings(p,bridge)
        self.assertEqual(d["candidates"],[]);self.assertEqual(len(d["skipped"]),1)
    def test_animated_not_drafted(self):
        self.files[path+".mcmeta"]=b"{}";self.write(self.files)
        with bridge.Pack(self.src) as p:self.assertEqual(draft_mappings(p,bridge)["candidates"],[])
    def test_case_parent_collision(self):
        for paths in [{"A":b"a","a/b":b"b"},{"A/x.png":b"a","a/y.png":b"b"},{"a/b":b"x","A":b"x"}]:
            self.write(paths);self.assertRaises(ValueError,bridge.Pack,self.src)
    def test_no_overwrite(self):
        self.out.mkdir();(self.out/"keep").write_text("keep")
        self.assertRaises(ValueError,process,self.args(),bridge)
        self.assertEqual((self.out/"keep").read_text(),"keep")
    def test_invalid_spec_no_output(self):
        self.spec.write_text("{}")
        self.assertRaises(ValueError,process,self.args(spec=self.spec),bridge)
        self.assertFalse(self.out.exists())
    def test_unauthorized_pipeline(self):
        def never(*a):self.fail("unexpected downloader")
        self.assertRaises(ValueError,process,self.args(source="https://example.com/pack.zip"),bridge,downloader=never)
        self.assertFalse(self.out.exists())
    def test_invalid_scheme(self):
        self.assertRaises(ValueError,process,self.args(source="http://example.com/pack.zip"),bridge)
    def test_cli_process(self):
        with patch("builtins.print"):
            self.assertEqual(bridge.main(["process",str(self.src),"--spec",str(self.spec),"--out",str(self.out)]),0)
        self.assertTrue((self.out/"pipeline-report.json").is_file())
    def test_stdin_url_no_echo_in_output(self):
        def fake(url,p,auth):
            self.assertEqual(url,"https://example.com/p?token=abc")
            p.write_bytes(self.src.read_bytes());return {"bytes":p.stat().st_size}
        with patch("sys.stdin",io.StringIO("https://example.com/p?token=abc\n")):
            result=process(self.args(source=None,url_stdin=True,authorized_download=True),bridge,downloader=fake)
        self.assertNotIn("token=abc",json.dumps(result))

if __name__=="__main__":unittest.main()

