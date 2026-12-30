import copy
import json
from pathlib import Path
import struct
import tempfile
import unittest
import uuid
import zipfile
import zlib
from pack_bridge import Pack,audit,plan,build,verify,loads,dump,png_structure,MAX_MEMBER,main

def png(w=16,h=16):
    def chunk(tag,body):return struct.pack(">I",len(body))+tag+body+struct.pack(">I",zlib.crc32(tag+body)&0xffffffff)
    data=b"".join(b"\0"+bytes([0,150,92,255])*w for _ in range(h))
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(data))+chunk(b"IEND",b"")

path="assets/example/textures/item/token.png"
def data():
 return {"pack_name":"Test","pack_uuid":str(uuid.uuid4()),"version":[1,0,0],"min_engine_version":[1,21,0],"items":[
 {"java_item":"minecraft:paper","type":"definition","model":"example:token","bedrock_identifier":"example:token","texture":path,
  "confirmed_flat_icon":True,"mapping_confirmed":True,"source_evidence":"fictional test"}]}

class Bridge(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);self.src=self.root/"java.zip"
  self.write(self.src,{"pack.mcmeta":b'{"pack":{"pack_format":46,"description":"fixture"}}',path:png()})
  self.spec=data()
 def tearDown(self):self.temp.cleanup()
 def write(self,where,files):
  with zipfile.ZipFile(where,"w") as z:
   for n,v in files.items():z.writestr(n,v)
 def reject(self,fn):
  with self.assertRaises(ValueError):fn()
 def test_audit(self):
  with Pack(self.src) as p:
   x=audit(p);self.assertEqual(x["kind"],"java");self.assertEqual(x["counts"]["png"],1);self.assertEqual(x["texture_candidates"],[path])
 def test_directory(self):
  d=self.root/"pack";d.mkdir();(d/"pack.mcmeta").write_text("{}");(d/path).parent.mkdir(parents=True);(d/path).write_bytes(png())
  with Pack(d) as p:self.assertEqual(audit(p)["kind"],"java");self.assertEqual(len(plan(p,self.spec)[3]),1)
 def test_zip_paths(self):
  for name in ("../outside","/absolute","C:/bad","a\\b","a//b","a/./bad","a/../bad"):
   with self.subTest(name=name):
    z=self.root/"bad.zip";self.write(z,{name:b"x"});self.reject(lambda:Pack(z))
 def test_duplicate_case(self):
  z=self.root/"bad.zip";self.write(z,{"a.png":b"a","A.png":b"b"});self.reject(lambda:Pack(z))
 def test_file_folder_collision(self):
  z=self.root/"bad.zip";self.write(z,{"a":b"a","a/b":b"b"});self.reject(lambda:Pack(z))
 def test_symlink(self):
  z=self.root/"bad.zip"
  with zipfile.ZipFile(z,"w") as f:
   i=zipfile.ZipInfo("a");i.create_system=3;i.external_attr=0o120777<<16;f.writestr(i,"target")
  self.reject(lambda:Pack(z))
 def test_large_member(self):
  z=self.root/"bad.zip";self.write(z,{"a":b"0"*(MAX_MEMBER+1)});self.reject(lambda:Pack(z))
 def test_png_crc(self):
  b=bytearray(png());b[-1]^=1;self.reject(lambda:png_structure(bytes(b)))
 def test_png_dimensions(self):self.reject(lambda:png_structure(png(4097,1)))
 def test_png_wrong_type(self):self.reject(lambda:png_structure(b"not png"))
 def test_png_trailing(self):self.reject(lambda:png_structure(png()+b"x"))
 def test_duplicate_json(self):self.reject(lambda:loads(b'{"x":1,"x":2}'))
 def test_nonfinite_json(self):self.reject(lambda:loads(b'{"x":NaN}'))
 def test_unconfirmed(self):
  with Pack(self.src) as p:
   for key in ("mapping_confirmed","confirmed_flat_icon"):
    d=copy.deepcopy(self.spec);del d["items"][0][key];self.reject(lambda:plan(p,d))
 def test_missing_texture(self):
  with Pack(self.src) as p:
   self.spec["items"][0]["texture"]="assets/example/textures/item/missing.png";self.reject(lambda:plan(p,self.spec))
 def test_animated(self):
  z=self.root/"animation.zip";self.write(z,{"pack.mcmeta":b"{}",path:png(),path+".mcmeta":b"{}"})
  with Pack(z) as p:self.reject(lambda:plan(p,self.spec))
 def test_no_java_root(self):
  z=self.root/"wrong.zip";self.write(z,{path:png()})
  with Pack(z) as p:self.reject(lambda:plan(p,self.spec))
 def test_duplicate_selector(self):
  d=copy.deepcopy(self.spec["items"][0]);d["bedrock_identifier"]="example:other";self.spec["items"].append(d)
  with Pack(self.src) as p:self.reject(lambda:plan(p,self.spec))
 def test_duplicate_bedrock(self):
  d=copy.deepcopy(self.spec["items"][0]);d["model"]="example:other";self.spec["items"].append(d)
  with Pack(self.src) as p:self.reject(lambda:plan(p,self.spec))
 def test_mixed_types(self):
  d=copy.deepcopy(self.spec["items"][0]);d["custom_model_data"]=5
  with Pack(self.src) as p:
   self.spec["items"]=[d];self.reject(lambda:plan(p,self.spec))
 def test_legacy(self):
  d=copy.deepcopy(self.spec["items"][0]);d.pop("model");d["type"]="legacy";d["custom_model_data"]=5;self.spec["items"]=[d]
  with Pack(self.src) as p:
   m=plan(p,self.spec)[2];self.assertEqual(m["items"]["minecraft:paper"][0]["custom_model_data"],5)
   d["custom_model_data"]=True;self.reject(lambda:plan(p,self.spec))
 def test_export_and_verify(self):
  out=self.root/"new"
  with Pack(self.src) as p:
   r=build(p,self.spec,out);self.assertEqual(r["count"],1);self.reject(lambda:build(p,self.spec,out))
  mapping=loads((out/"custom_mappings/bhh_items.json").read_bytes())
  with Pack(out/"pack.mcpack") as p:
   self.assertEqual(verify(p,mapping)["item_count"],1)
   m=loads(p.read("manifest.json"));self.assertNotEqual(m["header"]["uuid"],m["modules"][0]["uuid"])
   atlas=loads(p.read("textures/item_texture.json"));actual=atlas["texture_data"]["example:token"]["textures"][0]+".png"
   self.assertEqual(p.read(actual),png())
   mapping["items"]["minecraft:paper"][0]["bedrock_options"]["icon"]="missing";self.reject(lambda:verify(p,mapping))
 def test_verify_version(self):
  out=self.root/"new"
  with Pack(self.src) as p:build(p,self.spec,out)
  with Pack(out/"pack.mcpack") as p:self.reject(lambda:verify(p,{"format_version":1,"items":{}}))
 def test_bad_uuid_and_triple(self):
  for k,v in (("pack_uuid","bad"),("version",[1,True,0]),("min_engine_version",["1",21,0])):
   with self.subTest(k=k):
    d=copy.deepcopy(self.spec);d[k]=v
    with Pack(self.src) as p:self.reject(lambda:plan(p,d))
 def test_no_overwrite(self):
  out=self.root/"keep";out.mkdir();(out/"notes").write_text("keep")
  with Pack(self.src) as p:self.reject(lambda:build(p,self.spec,out))
  self.assertEqual((out/"notes").read_text(),"keep")
 def test_validation_before_write(self):
  out=self.root/"new";self.spec["items"][0]["source_evidence"]=""
  with Pack(self.src) as p:self.reject(lambda:build(p,self.spec,out))
  self.assertFalse(out.exists())

if __name__=="__main__":unittest.main()
