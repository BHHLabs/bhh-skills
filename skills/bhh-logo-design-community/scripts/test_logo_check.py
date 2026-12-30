import tempfile
import unittest
from pathlib import Path
from logo_check import audit, mono, preview, main, MAX_BYTES

def svg(body, vb="0 0 256 256", extra=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" {extra}>{body}</svg>'.encode()

GOOD=svg('<path fill="#123456" d="M0 0 L20 20 Z"/><circle fill="none" stroke="black" r="10" cx="20" cy="20"/>')

class Check(unittest.TestCase):
    def test_good(self): self.assertEqual(audit(GOOD)[1]["errors"],[])
    def test_bad_root(self): self.assertTrue(audit(b"<svg/>")[1]["errors"])
    def test_bad_xml(self): self.assertTrue(audit(b"<svg")[1]["errors"])
    def test_viewbox(self):
        for vb in ("", "0 0 0 1", "0 0 NaN 1", "0 0 1e999 10", "0 0 -1 10"):
            with self.subTest(vb=vb): self.assertTrue(audit(svg("<path d='M0 0Z'/>",vb))[1]["errors"])
    def test_dtd(self): self.assertTrue(audit(b'<!DOCTYPE svg [<!ENTITY x "x">]>'+GOOD)[1]["errors"])
    def test_utf16(self): self.assertTrue(audit(GOOD.decode().encode("utf-16"))[1]["errors"])
    def test_script(self): self.assertTrue(audit(svg("<script>1</script>"))[1]["errors"])
    def test_event(self): self.assertTrue(audit(svg('<circle r="2" onload="alert(1)"/>'))[1]["errors"])
    def test_foreign(self): self.assertTrue(audit(svg('<foreignObject><div/></foreignObject>'))[1]["errors"])
    def test_image(self): self.assertTrue(audit(svg('<image href="https://example.com/a"/>'))[1]["errors"])
    def test_paint_url(self): self.assertTrue(audit(svg('<rect width="1" height="1" fill="url(https://example.com/a)"/>'))[1]["errors"])
    def test_live_text(self): self.assertTrue(audit(svg('<text>Logo</text>'))[1]["errors"])
    def test_css(self): self.assertTrue(audit(svg('<circle r="1" style="fill:red"/>'))[1]["errors"])
    def test_no_drawables(self): self.assertTrue(audit(svg('<title>test</title>'))[1]["errors"])
    def test_size(self): self.assertTrue(audit(b"x"*(MAX_BYTES+1))[1]["errors"])
    def test_negative_radius(self): self.assertTrue(audit(svg('<circle r="-1"/>'))[1]["errors"])
    def test_bad_opacity(self): self.assertTrue(audit(svg('<circle r="1" opacity="2"/>'))[1]["errors"])
    def test_mono(self):
        result=mono(GOOD,"#FFFFFF")
        self.assertIn(b'fill="none"',result); self.assertIn(b'stroke="#FFFFFF"',result)
        self.assertNotIn(b"#123456",result);self.assertFalse(audit(result)[1]["errors"])
    def test_nonpaint(self):
        for c in ("none","url(x)","red"):
            with self.assertRaises(ValueError): mono(GOOD,c)
    def test_preview(self):
        result=preview(GOOD,"<img src=x>")
        self.assertIn("&lt;img src=x&gt;",result)
        self.assertEqual(result.count("data:image/svg+xml;base64,"),10)
        self.assertIn("default-src 'none'",result)
        self.assertIn('width="16" height="16"',result)
    def test_preview_rejects(self):
        with self.assertRaises(ValueError): preview(svg("<script/>"),"bad")
    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.svg";p.write_bytes(GOOD)
            self.assertEqual(main(["mono",str(p),"--out",str(p),"--color","black"]),2)
            self.assertEqual(p.read_bytes(),GOOD)
            q=Path(d)/"out.html";q.write_text("keep")
            self.assertEqual(main(["preview",str(p),"--out",str(q)]),2)
            self.assertEqual(q.read_text(),"keep")

if __name__=="__main__":unittest.main()
