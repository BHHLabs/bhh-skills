"""Explicit real-browser fixture test; requires installed Playwright/Chromium."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from smoke import run

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/good":
            html = b'<meta name="viewport" content="width=device-width"><h1>OK</h1>'
        elif self.path == "/bad":
            html = b'<meta name="viewport" content="width=device-width"><h1 style="width:3000px">Bad</h1><script>console.error("fixture")</script>'
        else:
            self.send_error(404);return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers();self.wfile.write(html)
    def log_message(self,*_):pass

class BrowserSmoke(unittest.TestCase):
    def test_real_fixture(self):
        with ThreadingHTTPServer(("127.0.0.1",0),Handler) as server, TemporaryDirectory() as d:
            t=Thread(target=server.serve_forever,daemon=True);t.start()
            try:
                base=f"http://127.0.0.1:{server.server_port}"
                cfg={"url":base+"/good","viewports":[320,1280],"visible":["h1"],"timeout_ms":5000}
                a=run(cfg,Path(d)/"good")
                self.assertTrue(a["ok"],a)
                self.assertTrue((Path(d)/"good"/"viewport-320.png").is_file())
                cfg["url"]=base+"/bad"
                b=run(cfg,Path(d)/"bad")
                self.assertFalse(b["ok"],b)
                for view in b["results"]:
                    self.assertIn("horizontal-overflow",view["issues"])
                    self.assertIn("console-error",view["issues"])
            finally:
                server.shutdown();t.join()

if __name__=="__main__":unittest.main()
