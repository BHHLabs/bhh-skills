"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const root=path.join(__dirname,"..");
const data=require("../docs/assets/prompt-data.js");
const {buildBhhSkillPrompt,animationTitlePolicy}=require("../docs/assets/prompt-studio.js");
const catalog=JSON.parse(fs.readFileSync(path.join(root,"skills-catalog.json"),"utf8"));
assert.equal(data.length,catalog.count);
assert.deepEqual(data.map(x=>x.id).sort(),catalog.skills.map(x=>x.id).sort());
let count=0;
const library=fs.readFileSync(path.join(root,"docs/skills.html"),"utf8");
const install=fs.readFileSync(path.join(root,"docs/install.html"),"utf8");
const select=install.match(/<select id="ig-skill">([\s\S]*?)<\/select>/)[1];
const opts=[...select.matchAll(/<option value="([^"]+)" data-zip="([^"]*)"[^>]*>([^<]+)<\/option>/g)];
assert.equal(opts.length,catalog.count);
assert.deepEqual(opts.map(x=>x[1]).sort(),catalog.skills.map(x=>x.id).sort());
for(const [,id,zip,label] of opts){
  const item=catalog.skills.find(x=>x.id===id);
  assert.ok(label.endsWith(" · "+item.version),id+" install version");
  if(zip)assert.ok(fs.existsSync(path.join(root,"downloads",zip)),id+" download exists");
  const card=library.match(new RegExp('<article class="lb-card" id="'+id+'"[\\s\\S]*?<\\/article>'));
  assert.ok(card&&card[0].includes('class="lb-version">'+item.version+'<'),id+" library card version");
}
const groupCounts=[...library.matchAll(/data-lb-card data-group="([0-3])"/g)].reduce((a,x)=>(a[Number(x[1])]++,a),[0,0,0,0]);
assert.equal(groupCounts.reduce((a,b)=>a+b,0),catalog.count);
for(const [i,num] of groupCounts.entries()){
  const group=library.match(new RegExp('data-lb-group="'+i+'"[\\s\\S]*?<\\/button>'));
  assert.ok(group&&group[0].includes('<small>'+num+' skill</small>'),"group count "+i);
}
assert.ok(library.includes('<strong>'+catalog.count+'</strong>')&&library.includes('value="'+catalog.count+'" data-vi="Tất cả"'));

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
  if(item.id==="bhh-hoat-hinh-2d-viet"){
    assert.ok(prompt.startsWith("Dùng https://github.com/"));
    assert.ok(prompt.includes("/skills/bhh-hoat-hinh-2d-viet/SKILL.md")&&!prompt.includes("/skills/bhh-image-creator/SKILL.md"));
    assert.ok(prompt.includes("Không mất phí, không giả lập kết quả")&&prompt.includes("tiếng Việt"));
  }else assert.ok(prompt.includes(item.id)&&prompt.includes(item.rule)&&prompt.includes(item.deliverable)&&prompt.includes("tiếng Việt"));
  for(const v of values)assert.ok(prompt.includes(v));
  assert.ok(!prompt.includes("Thông tin chưa nhập"));
  const partial=buildBhhSkillPrompt(item,{values:[],extra:""},"en","plan");
  if(item.id==="bhh-hoat-hinh-2d-viet"){
    assert.ok(partial.includes("Hành trình của một giọt nước")&&partial.includes("tiếng Anh")&&partial.includes("Chỉ lập phương án"));
    const custom=buildBhhSkillPrompt(item,{values:["Tấm ảnh lúc 5 giờ","6 cảnh"],extra:"Giữ ngoại hình An"},"vi","direct");
    const film=buildBhhSkillPrompt(item,{values,extra:"",viewerMode:"question",aspectMode:"16:9",fpsMode:"120"},"vi","direct");
    assert.ok(film.includes("Tương tác khán giả")&&film.includes("120fps")&&film.includes("ngang 16:9")&&film.includes("require_motion=true")&&film.includes("require_audio=true"));
    const combined=buildBhhSkillPrompt(item,{values,extra:"",skillMode:"art"},"vi","direct");
    assert.ok(combined.includes("/skills/bhh-hoat-hinh-2d-viet/SKILL.md")&&combined.includes("/skills/bhh-image-creator/SKILL.md")&&!combined.includes("/skills/bhh-voice-studio/SKILL.md"));
    const withVoice=buildBhhSkillPrompt(item,{values,extra:"",skillMode:"voice"},"vi","direct");
    assert.ok(withVoice.includes("/skills/bhh-hoat-hinh-2d-viet/SKILL.md")&&withVoice.includes("/skills/bhh-voice-studio/SKILL.md")&&!withVoice.includes("/skills/bhh-image-creator/SKILL.md"));
    const noTitle=buildBhhSkillPrompt(item,{values:["Tấm ảnh"],extra:"",titleMode:"none"},"vi","direct");
    assert.ok(noTitle.includes("Không hiển thị tiêu đề ở bất kỳ thời điểm nào")&&!noTitle.includes("Chỉ giữ tiêu đề mở đầu"));
    const typedTitle=animationTitlePolicy({titleMode:"opening",titleText:"Tên phim"});assert.ok(typedTitle.includes("Tên phim")&&typedTitle.includes("2–3 giây"));
    const cinematic=animationTitlePolicy({titleMode:"none",subtitleMode:"outline",transitionMode:"fade"});assert.ok(cinematic.includes("viền mỏng, không nền")&&cinematic.includes("tan mờ tự nhiên")&&cinematic.includes("không giống slide bài giảng"));
    assert.ok(custom.includes("Tấm ảnh lúc 5 giờ")&&custom.includes("6 cảnh")&&custom.includes("Giữ ngoại hình An")&&!custom.includes("Hành trình của một giọt nước"));
  }else assert.ok(partial.includes("Thông tin chưa nhập")&&partial.includes("tiếng Anh")&&partial.includes("Chỉ lập phương án"));
  assert.ok(!partial.includes("undefined"));
  count+=2;
}
const logo=data.find(x=>x.id==="bhh-logo-design-community");
assert.ok(logo.fields.length>=12);
assert.ok(logo.fields[0].choices.length>=12&&logo.fields[1].choices.includes("Anime / chibi + lettering nổi"));
console.log(count+" filled/empty prompt cases passed; catalog coverage, logo category/style, links verified (not model behavior).");
