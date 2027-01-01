"use strict";
const ANIMATION_SKILL_ID="bhh-hoat-hinh-2d-viet";
function animationTitlePolicy(d={}){
  const base="Không chèn nhãn đánh số cảnh (01/06, Bước 1…), không thêm huy hiệu góc màn hình hay thanh tiến trình.";
  const title=String(d.titleText||"").trim();
  const titleRule=d.titleMode==="none"?"Không hiển thị tiêu đề ở bất kỳ thời điểm nào.":"Chỉ giữ tiêu đề mở đầu ở 2–3 giây đầu"+(title?" với nội dung “"+title+"”":" (dùng tên chủ đề)")+", sau đó ẩn hoàn toàn tiêu đề.";
  const subtitles=d.subtitleMode==="outline"?"Chỉ dùng phụ đề tiếng Việt sạch ở phía dưới, chữ có viền mỏng, không nền.":d.subtitleMode==="soft"?"Giữ phụ đề tiếng Việt phía dưới, nền mờ nhẹ, không đóng khung cứng.":"Giữ phụ đề tiếng Việt sạch ở phía dưới, kiểu chữ/UI tối giản như phim ngắn, không đóng khung cứng.";
  const transition=d.transitionMode==="fade"?"Chuyển cảnh tan mờ tự nhiên (transition type dissolve, seconds 0.25 ở cảnh sau), giữ nguyên timeline và không trộn phụ đề cũ.":d.transitionMode==="cut"?"Cắt cảnh theo hành động liên tục, không dùng thẻ chuyển cảnh dạng slide.":"Chuyển cảnh mượt bằng camera và cut đúng hành động; dissolve 0.25 giây khi đổi không gian/thời gian, giữ khung sạch.";
  return [base,titleRule,subtitles,transition,"Tạo cảm giác phim hoạt hình điện ảnh liền mạch, không giống slide bài giảng."].join(" ");
}

function buildAnimationPrompt(current,d,answerLanguage,workMode){
  const raw=current.fields.map((f,i)=>String((d.values||[])[i]||"").trim());
  const filled=raw.some(Boolean);
  const v=filled?raw:current.fields.map(f=>f.example);
  const topic=v[0],title=topic?(/^video\s/i.test(topic)?topic:"video hoạt hình chủ đề "+topic):"video hoạt hình theo yêu cầu bên dưới";
  const parts=[
    "Dùng https://github.com/BHHLabs/bhh-skills/blob/main/skills/bhh-hoat-hinh-2d-viet/SKILL.md dựng "+title+".",
    "Đọc SKILL.md và dùng đúng script. Nếu không đọc được GitHub, đính kèm TXT hướng dẫn hoặc ZIP hoạt hình; không giả vờ đã cài/chạy.",
    "Yêu cầu: "+(v[1]||"Lập 4–6 cảnh nối tiếp theo chủ đề, chọn thời lượng và tỉ lệ phù hợp, nêu giả định nếu chưa ấn định. Không tự đổi nội dung quan trọng."),
    v[2]||"Bổ sung đạo cụ, giữ nhân vật nhất quán và tạo timeline với chuyển động pose/keyframe, parallax nếu chọn 2.5D. Không biến phim thành slide tĩnh.",
    animationTitlePolicy(d),
    v[3]||"Tạo thuyết minh tiếng Việt thật, ưu tiên VieNeu-TTS v3 Turbo offline; Nano cho máy yếu, KorvaTTS nếu VieNeu không khả dụng. Chỉ tải model nếu được phép, căn phụ đề theo WAV thật.",
    v[4]||"Xuất MP4 có tiếng nếu chạy được; kiểm tra khung đầu/giữa/cuối, phụ đề và FFprobe xác nhận có luồng audio."
  ];
  if(d.skillMode==="art"){
    parts.splice(1,0,"Phối hợp thêm BHH Image Creator: https://github.com/BHHLabs/bhh-skills/blob/main/skills/bhh-image-creator/SKILL.md. Dùng Image Creator tạo bộ nền, nhân vật và đạo cụ phù hợp; giữ ngoại hình nhất quán, tách lớp/pose khi cần, bàn giao asset thực tế cho renderer Hoạt Hình.");
  }else if(d.skillMode==="voice"){
    parts.splice(1,0,"Phối hợp thêm BHH Voice Studio: https://github.com/BHHLabs/bhh-skills/blob/main/skills/bhh-voice-studio/SKILL.md. Dùng danh mục preset chọn giọng tiếng Việt, ưu tiên VieNeu-TTS Turbo, xuất WAV/SRT thật và ghép vào video Hoạt Hình.");
  }
  if(d.viewerMode==="question")parts.push("Tương tác khán giả: mở đầu hỏi người xem, cho 2–3 giây suy nghĩ, bật mí bằng hành động, cuối video đặt câu hỏi để bình luận. MP4 tuyến tính, không giả người xem đã trả lời.");
  const aspect=d.aspectMode==="16:9"?"ngang 16:9 (1280×720 hoặc 1920×1080), dùng nền ngang riêng và sprite, không kéo giãn dọc":"dọc 9:16 (720×1280 hoặc 1080×1920)";
  const fps=["24","25","30","60","120"].includes(String(d.fpsMode))?String(d.fpsMode):"30";
  parts.push("Định dạng ưu tiên: "+aspect+", "+fps+"fps. FPS xuất không phải số drawing độc lập; kiểm FFprobe.");
  if(workMode!=="plan")parts.push("Đặt require_motion=true để từ chối chỉ pan/zoom ảnh; mỗi cảnh cần pose hoặc đạo cụ chuyển động. Nếu yêu cầu có thoại, đặt require_audio=true, không giao bản im tiếng như đã xong.");
  if(!topic)parts.push("Chỉ hỏi chủ đề nếu không thể suy ra từ các yêu cầu đã nhập; không tự thay bằng chủ đề mẫu.");
  if(String(d.extra||"").trim())parts.push("Yêu cầu thêm: "+String(d.extra).trim());
  parts.push(workMode==="plan"?"Chỉ lập phương án hoặc bản nháp trong lượt này; không gọi công cụ render hay ghi ra hệ thống bên ngoài.":"Không mất phí, không giả lập kết quả. Nếu thiếu tính năng chuyển động, bổ sung renderer và kiểm thử trong phạm vi được phép; nếu không thể tạo WAV/MP4, báo blocker cụ thể, không xuất bản im tiếng như đã hoàn tất. Bàn giao tệp thật nếu có thể, không chỉ viết kịch bản.");
  parts.push("Trả lời bằng "+(answerLanguage==="en"?"tiếng Anh":"tiếng Việt")+".");
  return parts.join("\n\n");
}
function buildBhhSkillPrompt(current,d,answerLanguage,workMode){
  if(current.id===ANIMATION_SKILL_ID)return buildAnimationPrompt(current,d,answerLanguage,workMode);
  const parts=["Hãy sử dụng quy trình "+current.name+" ("+current.id+"). Nếu có SKILL.md đã cài hoặc được cung cấp, áp dụng đúng nội dung; nếu không, dựa vào hướng dẫn bên dưới và không giả đã gọi skill."];
  const entries=current.fields.map((f,i)=>({label:f.vi,value:(d.values[i]||"").trim()})).filter(x=>x.value);
  parts.push("THÔNG TIN CÔNG VIỆC:",...entries.map(x=>"- "+x.label+": "+x.value));
  if(entries.length!==current.fields.length)parts.push("- Thông tin chưa nhập: "+current.fields.filter((f,i)=>!(d.values[i]||"").trim()).map(f=>f.vi).join("; ")+". Chỉ hỏi nếu thiếu dữ kiện ảnh hưởng lớn; nếu không nêu giả định.");
  if(d.extra.trim())parts.push("- Yêu cầu thêm: "+d.extra.trim());
  parts.push("QUY TRÌNH VÀ TIÊU CHÍ:",current.rule,"SẢN PHẨM BÀN GIAO:",current.deliverable);
  parts.push(workMode==="plan"?"Chỉ lập phương án hoặc bản nháp, không ghi ra hệ thống bên ngoài.":"Làm trực tiếp khi đủ dữ kiện và quyền; mọi thao tác bên ngoài phạm vi cho phép cần phê duyệt.");
  parts.push("Trả lời bằng "+(answerLanguage==="en"?"tiếng Anh":"tiếng Việt")+". Không bịa số liệu, tệp, kết quả kiểm thử hoặc quyền truy cập. Không sử dụng dữ liệu riêng tư, token hoặc dịch vụ trả phí nếu chưa được phép. Nêu kết quả thực, hạn chế và bước tiếp theo.");
  return parts.join("\n")
 }
if(typeof module==="object"&&module.exports)module.exports={buildBhhSkillPrompt,animationTitlePolicy};
if(typeof document!=="undefined")(function(){
 const data=BHH_PROMPT_DATA;
 const el=id=>document.getElementById(id);
 const group=el("ps-group"),skill=el("ps-skill"),fields=el("ps-fields"),out=el("ps-output"),extra=el("ps-extra"),mode=el("ps-mode"),response=el("ps-language"),status=el("ps-status");
 const drafts=new Map();
 let current, manual=false;
 const lang=()=>document.documentElement.lang==="en"?"en":"vi";
 const tr=(vi,en)=>lang()==="en"?en:vi;
 const categories=[...new Set(data.map(x=>x.category))];
 const nameCategory=x=>x==="all"?tr("Tất cả nhóm","All categories"):x.split(" / ")[lang()==="en"?0:1];
 function option(value,label){const o=document.createElement("option");o.value=value;o.textContent=label;return o}
 function buildGroups(selected="all"){group.replaceChildren(option("all",nameCategory("all")),...categories.map(c=>option(c,nameCategory(c))));group.value=selected}
 function buildSkills(selected){const list=group.value==="all"?data:data.filter(x=>x.category===group.value);skill.replaceChildren(...list.map(x=>option(x.id,x.name)));skill.value=list.some(x=>x.id===selected)?selected:list[0].id}
 function saved(id){if(!drafts.has(id))drafts.set(id,{values:["","",""],extra:"",titleMode:"opening",titleText:"",subtitleMode:"minimal",transitionMode:"smooth",skillMode:"animation",viewerMode:"none",aspectMode:"9:16",fpsMode:"30"});return drafts.get(id)}
 function capture(){if(!current)return;const d=saved(current.id);d.values=[...fields.querySelectorAll("textarea,select")].map(x=>x.value);d.extra=extra.value;if(current.id===ANIMATION_SKILL_ID){d.skillMode=el("ps-animation-skill-mode").value;d.viewerMode=el("ps-animation-viewer-mode").value;d.aspectMode=el("ps-animation-aspect-mode").value;d.fpsMode=el("ps-animation-fps-mode").value;d.titleMode=el("ps-animation-title-mode").value;d.titleText=el("ps-animation-title-text").value;d.subtitleMode=el("ps-animation-subtitle-mode").value;d.transitionMode=el("ps-animation-transition-mode").value}}
 function describe(){el("ps-desc").textContent=current.description[lang()];el("ps-source").href="https://github.com/BHHLabs/bhh-skills/blob/main/skills/"+current.id+"/SKILL.md";el("ps-install").href="install.html?skill="+encodeURIComponent(current.id);const demo=el("ps-animation-demo");if(demo){demo.hidden=current.id!=="bhh-hoat-hinh-2d-viet";if(demo.hidden){demo.open=false;demo.querySelectorAll("video").forEach(v=>v.pause())}}const templates=el("ps-animation-templates");if(templates)templates.hidden=current.id!=="bhh-hoat-hinh-2d-viet";const install=el("ps-animation-install");if(install)install.hidden=current.id!=="bhh-hoat-hinh-2d-viet";const title=el("ps-animation-title-options");if(title)title.hidden=current.id!==ANIMATION_SKILL_ID;}
 function drawFields(){const d=saved(current.id);fields.replaceChildren();current.fields.forEach((f,i)=>{
  const label=document.createElement("label"),span=document.createElement("span"),ta=document.createElement(f.choices?"select":"textarea");
  span.textContent=f[lang()];ta.id="ps-input-"+i;if(f.choices){ta.append(option("",tr("Chọn nếu phù hợp","Select if applicable")),...f.choices.map(x=>option(x,x)))}else{ta.rows=3;ta.placeholder=f.example}ta.value=d.values[i]||"";ta.addEventListener("input",()=>{capture();generate()});label.append(span,ta);fields.append(label)
 });extra.value=d.extra;
 if(current.id===ANIMATION_SKILL_ID){el("ps-animation-skill-mode").value=d.skillMode||"animation";el("ps-animation-viewer-mode").value=d.viewerMode||"none";el("ps-animation-aspect-mode").value=d.aspectMode||"9:16";el("ps-animation-fps-mode").value=d.fpsMode||"30";el("ps-animation-title-mode").value=d.titleMode||"opening";el("ps-animation-title-text").value=d.titleText||"";el("ps-animation-subtitle-mode").value=d.subtitleMode||"minimal";el("ps-animation-transition-mode").value=d.transitionMode||"smooth";syncTitleTemplates(d)}
 describe()}
 function syncTitleTemplates(d){
   const mode=d.titleMode==="none";
   el("ps-animation-title-text-wrap").hidden=mode;el("ps-animation-title-text").disabled=mode;
   const policy=animationTitlePolicy(d);
   document.querySelectorAll("#ps-animation-templates textarea").forEach(t=>{if(!t.dataset.baseTemplate)t.dataset.baseTemplate=t.value;t.value=t.dataset.baseTemplate.replace(/Không chèn nhãn đánh số cảnh[^\n]*/u,policy)});
 }
 function promptText(){return buildBhhSkillPrompt(current,saved(current.id),response.value,mode.value)}
 function generate(){manual=false;out.value=promptText();status.textContent=""}
 function selectSkill(){capture();current=data.find(x=>x.id===skill.value);drawFields();generate()}
 group.addEventListener("change",()=>{capture();buildSkills(current?.id);selectSkill()});
 skill.addEventListener("change",selectSkill);
 ["ps-animation-skill-mode","ps-animation-viewer-mode","ps-animation-aspect-mode","ps-animation-fps-mode","ps-animation-title-mode","ps-animation-title-text","ps-animation-subtitle-mode","ps-animation-transition-mode"].forEach(id=>{const x=el(id);if(x)x.addEventListener(id.endsWith("mode")?"change":"input",()=>{capture();syncTitleTemplates(saved(current.id));generate()})});
 extra.addEventListener("input",()=>{capture();generate()});mode.addEventListener("change",generate);response.addEventListener("change",generate);
 el("ps-example").addEventListener("click",()=>{const d=saved(current.id);d.values=current.fields.map(f=>f.example);d.extra="";drawFields();generate();status.textContent=tr("Đã điền ví dụ; bạn có thể chỉnh sửa.","Example filled; edit as needed.")});
 el("ps-reset").addEventListener("click",()=>{drafts.delete(current.id);drawFields();generate();status.textContent=tr("Đã xóa nội dung của skill này.","Fields cleared for this skill.")});
 el("ps-regenerate").addEventListener("click",()=>{capture();generate();status.textContent=tr("Đã tạo lại prompt từ các trường.","Prompt regenerated from fields.")});
 out.addEventListener("input",()=>{manual=true;status.textContent=tr("Đã sửa tay. Nếu thay đổi trường, prompt sẽ được tạo lại.","Manually edited. Changing fields regenerates the prompt.")});
 el("ps-copy").addEventListener("click",async()=>{try{if(!navigator.clipboard)throw Error();await navigator.clipboard.writeText(out.value);status.textContent=tr("Đã sao chép prompt.","Prompt copied.")}catch{out.focus();out.select();try{if(document.execCommand("copy")){status.textContent=tr("Đã sao chép prompt.","Prompt copied.");return}}catch{}status.textContent=tr("Không thể tự sao chép. Văn bản đã được chọn; hãy bấm sao chép.","Automatic copy unavailable. Text selected; use Copy.")}});
 el("ps-download").addEventListener("click",()=>{const url=URL.createObjectURL(new Blob([out.value],{type:"text/plain;charset=utf-8"})),a=document.createElement("a");a.href=url;a.download=current.id+"-prompt.txt";document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);status.textContent=tr("Đã yêu cầu tải tệp TXT.","TXT download requested.")});
 el("lang").addEventListener("click",()=>{capture();const id=current.id,g=group.value,old=out.value,wasManual=manual;buildGroups(g);buildSkills(id);drawFields();if(wasManual){out.value=old;manual=true}else generate();extra.placeholder=tr("Ví dụ: không dùng API trả phí; chỉ sửa bản sao…","Example: no paid API; edit a copy only…")});
 const initial=new URLSearchParams(location.search).get("skill");
 document.querySelectorAll(".ps-template-copy").forEach(b=>b.addEventListener("click",async()=>{const source=el(b.dataset.promptId),msg=el(b.dataset.promptId==="ps-animation-install-cmd"?"ps-install-copy-status":"ps-animation-copy-status");try{if(!navigator.clipboard)throw Error();await navigator.clipboard.writeText(source.value);msg.textContent=tr("Đã sao chép prompt mẫu.","Template copied.")}catch{source.focus();source.select();try{if(document.execCommand("copy")){msg.textContent=tr("Đã sao chép prompt mẫu.","Template copied.");return}}catch{}msg.textContent=tr("Đã chọn prompt; hãy bấm sao chép.","Prompt selected; copy manually.")}}));
 buildGroups();buildSkills(initial);selectSkill();
 extra.placeholder=tr("Ví dụ: không dùng API trả phí; chỉ sửa bản sao…","Example: no paid API; edit a copy only…")
})();
