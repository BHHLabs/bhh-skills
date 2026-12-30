"use strict";
(function(){
 const query=document.getElementById("lb-query"),size=document.getElementById("lb-size"),cards=[...document.querySelectorAll("[data-lb-card]")],groups=[...document.querySelectorAll("[data-lb-group]")],pages=document.getElementById("lb-pages"),count=document.getElementById("lb-count"),empty=document.getElementById("lb-empty");
 const norm=s=>String(s).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/đ/g,"d");
 const tr=(v,e)=>document.documentElement.lang==="en"?e:v;
 let group="all",page=1;
 function matching(){const term=norm(query.value.trim());return cards.filter(c=>(group==="all"||c.dataset.group===group)&&norm(c.dataset.search).includes(term))}
 function button(label,disabled,fn,current=false){const b=document.createElement("button");b.type="button";b.textContent=label;b.disabled=disabled;if(current)b.setAttribute("aria-current","page");b.addEventListener("click",fn);return b}
 function render(){const list=matching(),limit=Number(size.value),total=Math.max(1,Math.ceil(list.length/limit));page=Math.max(1,Math.min(total,page));const from=(page-1)*limit,to=Math.min(page*limit,list.length),shown=new Set(list.slice(from,to));cards.forEach(c=>c.hidden=!shown.has(c));empty.hidden=list.length!==0;count.textContent=list.length?tr(`${from+1}–${to} / ${list.length} skill`,`${from+1}–${to} / ${list.length} skills`):tr("0 skill","0 skills");pages.replaceChildren();if(total>1){const jump=p=>{page=p;render();document.getElementById("lb-grid").scrollIntoView({block:"start",behavior:"auto"})};pages.append(button(tr("‹ Trước","‹ Previous"),page===1,()=>jump(page-1)));for(let n=1;n<=total;n++)pages.append(button(String(n),false,()=>jump(n),n===page));pages.append(button(tr("Sau ›","Next ›"),page===total,()=>jump(page+1)))}}
 groups.forEach(b=>b.addEventListener("click",()=>{group=b.dataset.lbGroup;groups.forEach(x=>x.setAttribute("aria-pressed",String(x===b)));page=1;render()}));
 query.addEventListener("input",()=>{page=1;render()});size.addEventListener("change",()=>{page=1;render()});
 function localize(){query.placeholder=tr("Ví dụ: logo, web, kiểm thử…","e.g. logo, web, testing…");query.setAttribute("aria-label",tr("Tìm kỹ năng","Search skills"));render()}
 document.getElementById("lang").addEventListener("click",localize);localize();
 function openHash(){let id;try{id=decodeURIComponent(location.hash.slice(1))}catch{id=""}const match=cards.find(c=>c.id===id||c.querySelector('[id="viet-nhu-nguoi"]')&&id==="viet-nhu-nguoi");if(!match){render();return}query.value="";group="all";groups.forEach(x=>x.setAttribute("aria-pressed",String(x.dataset.lbGroup==="all")));page=Math.floor(cards.indexOf(match)/Number(size.value))+1;render();requestAnimationFrame(()=>match.scrollIntoView({block:"start",behavior:"auto"}))}
 window.addEventListener("hashchange",openHash);openHash();
})();
