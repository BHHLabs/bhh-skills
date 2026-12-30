"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const root=path.join(__dirname,"..");
const data=require("../docs/assets/prompt-data.js");
const {buildBhhSkillPrompt}=require("../docs/assets/prompt-studio.js");
const catalog=JSON.parse(fs.readFileSync(path.join(root,"skills-catalog.json"),"utf8"));
assert.equal(data.length,catalog.count);
assert.deepEqual(data.map(x=>x.id).sort(),catalog.skills.map(x=>x.id).sort());
let count=0;
const library=fs.readFileSync(path.join(root,"docs/skills.html"),"utf8");
for(const item of data){
  assert.ok(item.fields.length>=3);
  assert.equal(item.name,catalog.skills.find(x=>x.id===item.id).name);
  assert.ok(library.includes("prompt-studio.html?skill="+item.id));
  const values=item.fields.map(f=>f.example);
  for(const f of item.fields){
    assert.ok(f.vi&&f.en&&f.example);
    if(f.choices){assert.ok(f.choices.includes(f.example));assert.equal(new Set(f.choices).size,f.choices.length)}
  }
  const prompt=buildBhhSkillPrompt(item,{values,extra:"Không dùng API trả phí."},"vi","direct");
  assert.ok(prompt.includes(item.id)&&prompt.includes(item.rule)&&prompt.includes(item.deliverable)&&prompt.includes("tiếng Việt"));
  for(const v of values)assert.ok(prompt.includes(v));
  assert.ok(!prompt.includes("Thông tin chưa nhập"));
  const partial=buildBhhSkillPrompt(item,{values:[],extra:""},"en","plan");
  assert.ok(partial.includes("Thông tin chưa nhập")&&partial.includes("tiếng Anh")&&partial.includes("Chỉ lập phương án"));
  assert.ok(!partial.includes("undefined"));
  count+=2;
}
const logo=data.find(x=>x.id==="bhh-logo-design-community");
assert.ok(logo.fields.length>=12);
assert.ok(logo.fields[0].choices.length>=12&&logo.fields[1].choices.includes("Anime / chibi + lettering nổi"));
console.log(count+" filled/empty prompt cases passed; catalog coverage, logo category/style, links verified (not model behavior).");
