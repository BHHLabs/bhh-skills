"use strict";
(()=>{
 const select=document.getElementById("ig-skill"),source=document.getElementById("ig-source"),folder=document.getElementById("ig-skill-link"),zip=document.getElementById("ig-zip"),prompt=document.getElementById("ig-prompt"),cmd=document.getElementById("ig-cmd"),copy=document.getElementById("ig-copy"),status=document.getElementById("ig-zip-status"),tree=document.getElementById("ig-tree");
 const tr=(vi,en)=>document.documentElement.lang==="en"?en:vi;
 const root="https://github.com/BHHLabs/bhh-skills";
 const params=new URLSearchParams(location.search),requested=params.get("skill");
 if([...select.options].some(o=>o.value===requested))select.value=requested;
 function update(){const o=select.selectedOptions[0];if(!o)return;const id=o.value,file=o.dataset.zip;
  folder.href=root+"/tree/main/skills/"+id;source.href=root+"/blob/main/skills/"+id+"/SKILL.md";prompt.href="prompt-studio.html?skill="+encodeURIComponent(id);
  zip.hidden=!file;if(file)zip.href="https://raw.githubusercontent.com/BHHLabs/bhh-skills/main/downloads/"+encodeURIComponent(file);else zip.removeAttribute("href");
  status.textContent=file?tr("Có ZIP riêng cho skill đã chọn.","A standalone ZIP is available."):tr("Skill này chưa có ZIP riêng. Tải toàn kho và nén đúng thư mục skill theo mục Chuẩn bị.","No standalone ZIP. Download the repository and compress only that skill folder.");
  cmd.textContent="npx skills add BHHLabs/bhh-skills --skill "+id;copy.dataset.copy=cmd.textContent;
  tree.textContent=id+"/\n  SKILL.md\n  references/ ("+tr("nếu có","if present")+")\n  scripts/ ("+tr("nếu có","if present")+")\n  assets/ ("+tr("nếu có","if present")+")";
 }
 select.addEventListener("change",update);document.getElementById("lang").addEventListener("click",update);update();
 const platform=params.get("platform");if(platform){[...document.querySelectorAll("[data-platform]")].find(b=>b.dataset.platform===platform)?.click()}
})();
