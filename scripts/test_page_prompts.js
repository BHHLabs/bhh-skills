'use strict';
// Deterministic prompt and catalog tests. No browser, AI provider or API call.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(__dirname, '..');
const file = p => fs.readFileSync(path.join(root, p), 'utf8');
const {webStudioPrompt, webStudioOptions} = require('../docs/assets/web-studio.js');
let checks = 0;
const check = (ok, label) => { assert.ok(ok, label); checks++; };
for (const [group, options] of Object.entries(webStudioOptions)) {
  for (let mask = 0; mask < 2 ** options.length; mask++) {
    const selected = options.filter((_, i) => mask & (1 << i)).map(x => x[0]);
    const prompt = webStudioPrompt({[group]: selected});
    check(prompt.includes('ĐẶC TẢ TÍCH HỢP') && prompt.includes('DANH SÁCH') && prompt.includes('BÀN GIAO 6 MỤC') && prompt.includes('không giả đã đọc') && !prompt.includes('undefined'), `${group}/${mask}`);
  }
}
const combo = webStudioPrompt({types:['shop','game'], stacks:['static','php'], modules:['pagination','search','auth','admin'], assistants:['faq','ai','live'], customModules:'Chỉ bán sản phẩm số'});
for (const term of ['FAQ / AI / Người thật','Phân trang (1, 2, 3...)','Chỉ bán sản phẩm số','không giả tổng số trang','BÀN GIAO 6 MỤC']) check(combo.includes(term), term);
const html = file('docs/web-studio.html');
for (const [group, opts] of Object.entries(webStudioOptions)) for (const [id] of opts) check(html.includes(`name="${group}" value="${id}"`), `checkbox ${id}`);
const text = file('docs/assets/subject-guide.js');
const prefix = text.indexOf('const subjectsConfig=');
const configs = text.indexOf('const subjectPacks=', prefix);
const packEnd = text.indexOf(';\n(()=>', configs);
const cfg = JSON.parse(text.substring(prefix + 'const subjectsConfig='.length, configs).trim().replace(/;$/, ''));
const packs = JSON.parse(text.substring(configs + 'const subjectPacks='.length, packEnd));
const rel = /\]\((bhh-giao-duc-v[^/]+)\/README\.md\)/.exec(file('education/README.md'));
check(Boolean(rel),'active education release');
const base = `education/${rel[1]}/`;
const manifest = JSON.parse(file(base+'manifest.json'));
check(JSON.stringify(packs) === JSON.stringify(manifest),'site pack manifest matches');
for (const pack of packs) for (const n of pack.skills) {
  check(Array.isArray(cfg.actions[n]), `${pack.level}/${pack.role}/${n} action exists`);
  check(fs.existsSync(path.join(root,base,pack.filename)), `download ${pack.filename}`);
}
const context = vm.runInNewContext(text.slice(0,prefix)+'\nbhhGradingContext');
for(let m=0;m<16;m++) {
  const counts=Object.fromEntries(['matrix','exam','key','work'].map((x,i)=>[x,(m>>i)&1]));
  const prompt=context(counts);
  check(prompt.includes('không gửi tệp')&&prompt.includes('không tự cho 0')&&prompt.includes('giáo viên chốt điểm'),`grading ${m} safeguards`);
  check((prompt.match(/tệp đã chọn/g)||[]).length===Object.values(counts).reduce((a,b)=>a+b,0),`grading ${m} attachment counts`);
}
check(!context({matrix:-1,exam:1.5,key:Infinity,work:'1'}).includes('tệp đã chọn'),'invalid counts rejected');
const sh=file('docs/subject-guide.html');
for(const id of ['matrix','exam','key','work']) check(sh.includes(`id="sg-grade-${id}" type="file"`),`grading input ${id}`);
console.log(`${checks} deterministic prompt/config checks passed (not browser or AI behavior).`);

require("./test_prompt_studio.js");
