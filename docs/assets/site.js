"use strict";
const q=s=>document.querySelector(s), all=s=>Array.from(document.querySelectorAll(s));
let language="vi",filter="all",timer;
const store=(k,v)=>{try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch{}};
const norm=s=>s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/đ/g,"d");
function update(){if(!q("#query"))return;const term=norm(q("#query").value.trim()),cards=all(".skill");let n=0;cards.forEach(c=>{const show=(filter==="all"||c.dataset.group===filter)&&norm(c.dataset.search).includes(term);c.hidden=!show;if(show)n++});q("#count").textContent=n+" / "+cards.length;q("#empty").hidden=n!==0}
function setLanguage(v){language=v==="en"?"en":"vi";document.documentElement.lang=language;all("[data-en][data-vi]").forEach(el=>{el.textContent=el.dataset[language]});q("#lang").textContent=language==="vi"?"EN":"VI";q("#lang").setAttribute("aria-label",language==="vi"?"Switch to English":"Chuyển sang tiếng Việt");if(q("#query")){q("#query").placeholder=language==="vi"?"Tìm theo tên, chức năng…":"Search by name or purpose…";q("#query").setAttribute("aria-label",language==="vi"?"Tìm skill":"Search skills")}store("bhh-lang",language);update()}
function setTheme(v){const t=v==="light"?"light":"dark";document.documentElement.dataset.theme=t;q("#theme").textContent=t==="dark"?"☀":"☾";q("#theme").setAttribute("aria-label",t==="dark"?"Switch to light theme":"Switch to dark theme");store("bhh-theme",t)}
function notice(msg){const el=q("#toast");el.textContent=msg;el.hidden=false;clearTimeout(timer);timer=setTimeout(()=>{el.hidden=true},4000)}
async function copy(text){try{if(!navigator.clipboard)throw new Error("clipboard unavailable");await navigator.clipboard.writeText(text);notice(language==="vi"?"Đã sao chép":"Copied")}catch{window.prompt(language==="vi"?"Sao chép nội dung bên dưới:":"Copy the text below:",text)}}
q("#query")?.addEventListener("input",update);q("#lang").addEventListener("click",()=>setLanguage(language==="vi"?"en":"vi"));q("#theme").addEventListener("click",()=>setTheme(document.documentElement.dataset.theme==="dark"?"light":"dark"));
all("[data-filter]").forEach(b=>b.addEventListener("click",()=>{filter=b.dataset.filter;all("[data-filter]").forEach(x=>x.setAttribute("aria-pressed",String(x===b)));update()}));
all("[data-platform]").forEach(b=>b.addEventListener("click",()=>{all("[data-platform]").forEach(x=>x.setAttribute("aria-pressed",String(x===b)));all("[data-panel]").forEach(x=>x.hidden=x.dataset.panel!==b.dataset.platform)}));
all("[data-copy]").forEach(b=>b.addEventListener("click",()=>copy(b.dataset.copy)));
setLanguage(store("bhh-lang")||"vi");setTheme(store("bhh-theme")||"light");

let levelFilter="all",roleFilter="all";
function eduUpdate(){if(!q("#eduCount"))return;let visible=0;all(".level-card").forEach(card=>{const show=levelFilter==="all"||card.dataset.level===levelFilter;card.hidden=!show;card.querySelectorAll(".edu-pack").forEach(p=>{p.hidden=roleFilter!=="all"&&p.dataset.role!==roleFilter;if(show&&!p.hidden)visible++})});q("#eduCount").textContent=visible+" / 8"}
all("[data-level-filter]").forEach(b=>b.addEventListener("click",()=>{levelFilter=b.dataset.levelFilter;all("[data-level-filter]").forEach(x=>x.setAttribute("aria-pressed",String(x===b)));eduUpdate()}));
all("[data-role-filter]").forEach(b=>b.addEventListener("click",()=>{roleFilter=b.dataset.roleFilter;all("[data-role-filter]").forEach(x=>x.setAttribute("aria-pressed",String(x===b)));eduUpdate()}));
eduUpdate();

// Use real page links, with an optional level selected by the entry link.
const initialLevel=new URLSearchParams(location.search).get("level");
if(["tieu-hoc","thcs","thpt","dai-hoc"].includes(initialLevel))all("[data-level-filter]").find(b=>b.dataset.levelFilter===initialLevel)?.click();

/* The compact menu is shared by all six pages. */
(() => {
 const toggle=q("#menu-toggle"),nav=q("#main-nav"),row=q(".navrow");
 if(!toggle||!nav||!row)return;
 const mobile=window.matchMedia("(max-width: 980px)");
 function updateLabel(open){toggle.setAttribute("aria-label",language==="en"?(open?"Close menu":"Open menu"):(open?"Đóng menu":"Mở menu"));}
 function setOpen(open,focus=false){row.classList.toggle("menu-open",open);toggle.setAttribute("aria-expanded",String(open));updateLabel(open);if(focus)toggle.focus();}
 document.documentElement.classList.add("nav-ready");
 setOpen(false);
 toggle.addEventListener("click",()=>setOpen(toggle.getAttribute("aria-expanded")!=="true"));
 document.addEventListener("keydown",e=>{if(e.key==="Escape"&&toggle.getAttribute("aria-expanded")==="true")setOpen(false,true)});
 document.addEventListener("pointerdown",e=>{if(toggle.getAttribute("aria-expanded")==="true"&&!nav.contains(e.target)&&!toggle.contains(e.target))setOpen(false)});
 nav.addEventListener("click",e=>{if(e.target.closest("a"))setOpen(false)});
 q("#lang").addEventListener("click",()=>updateLabel(toggle.getAttribute("aria-expanded")==="true"));
 if(typeof mobile.addEventListener==="function")mobile.addEventListener("change",()=>setOpen(false));
})();
