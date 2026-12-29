const $=s=>document.querySelector(s),D=(s,e)=>String(s).split("|")[S.lang==="en"?1:0]??s;
const B=(location.pathname.match(/^\/p\/[^/]+/)||[""])[0],file=x=>B+"/f/"+encodeURIComponent(x);
let S,cur=0,sel=null,hist=[],fut=[],timer,saving=false,dirty=false,lockd={palette:false,font:false},shown=[];
const T={style:"Stil|Style",colors:"Boje|Colours",fonts:"Slova|Fonts",this:"Ovaj slajd|This slide",caption:"Opis ispod objave|Caption"};
const ISS={melts:"Crtež je skoro iste boje kao podloga. Promeni pozadinu.|The drawing is almost the colour of the ground. Change the ground.",stars:"Zvezdica se vidi na slici. Označi reč dugmetom „Istakni”.|A star shows on the picture. Mark a word with “Highlight”.",items:"Ovaj slajd ima stavke koje se ne vide. Izaberi listu ili poređenje.|This slide has items that are not shown. Choose list or comparison.",contrast:"Tekst se slabo vidi na ovoj podlozi.|The text is hard to see on this ground.",overlap:"Dva teksta stoje jedan preko drugog.|Two texts lie over each other.",handle:"Ime profila je predugačko.|The handle is too long.",empty:"Slajd je prazan. Klikni i napiši naslov, ili ga obriši.|The slide is empty. Click and write a title, or delete it.",picture:"Slika nedostaje. Dodaj je ponovo.|The picture is missing. Add it again.",overflow:"Tekst ne staje. Skrati ga ili smanji slova.|The text does not fit. Shorten it or make it smaller.",words:"Previše reči za jedan slajd. Podeli na dva.|Too many words for one slide. Split it in two.",hook:"Naslov prvog slajda je dug. Do 12 reči zaustavlja prst.|The first title is long. Up to 12 words stops the scroll.",small:"Neka slova su presitna za telefon.|Some text is too small for a phone.",glyph:"Font nema neko slovo (č, š, đ...), pa je ono iz drugog fonta. Dodaj drugi fajl fonta.|The font lacks a letter (č, š, đ...), so it comes from another font. Add another font file.",edge:"Tekst je preblizu ivici.|Text is too close to the edge."};
const PH={kicker:"Nadnaslov|Kicker",title:"Klikni i napiši naslov|Click and write a title",body:"Tekst|Text"};
const PN={kicker:"Nadnaslov|Kicker",title:"Naslov|Title",body:"Tekst|Text"},WHY={kicker:"Mali tekst iznad naslova|Small text above the title",body:"Rečenica ispod naslova|A sentence under the title"};
const el=(t,a={},...k)=>{const e=document.createElement(t);for(const x in a){if(x.startsWith("on"))e[x]=a[x];else if(x==="class")e.className=a[x];else if(a[x]!=null&&a[x]!==false)e.setAttribute(x,a[x]===true?"":a[x])}e.append(...k.filter(x=>x!=null));return e};
const say=(t,bad)=>{$("#saved").textContent=t;$("#saved").className=bad?"bad":""};

/* ---------- state ---------- */
const snap=()=>JSON.stringify(S);
const undoable=()=>{$("#undo").disabled=!hist.length;$("#redo").disabled=!fut.length};
function change(fn,keep){hist.push(snap());if(hist.length>80)hist.shift();fut=[];fn();undoable();cur=Math.max(0,Math.min(cur,S.slides.length-1));keep?light():draw();save()}
function step(a,b){if(!a.length)return;clearTimeout(capT);capT=0;b.push(snap());S=JSON.parse(a.pop());cur=Math.min(cur,S.slides.length-1);sel=null;draw();save()}
function save(){dirty=true;clearTimeout(timer);say(D("Čuvam…|Saving…"));timer=setTimeout(flush,450)}
let brandNow="";const sameBrand=()=>JSON.stringify(S.brand)===brandNow;   // the brand belongs to all posts: send it only when it was changed here
let rev="",down=false;
const WHYNOT={off:"Editor je zaustavljen i ništa se ne čuva. Reci Claude-u: „Ponovo pokreni editor.” Ovaj prozor ne zatvaraj, tekst je još tu.|The editor has stopped and nothing is being saved. Tell Claude: “Start the editor again.” Keep this window open, your text is still here.",
  broken:"Fajl ove objave je oštećen, pa ne mogu da ga pročitam. Reci Claude-u: „Popravi post.json ove objave.”|The file of this post is damaged and cannot be read. Tell Claude: “Repair the post.json of this post.”",
  gone:"Ova objava je obrisana u drugom prozoru. Tekst je još ovde.|This post was deleted in another window. Your text is still here."};
const offline=x=>{x=x===true?"off":x;if(x===down)return;const was=down;down=x;const b=$("#down");b.hidden=!x;if(x){b.replaceChildren(D(WHYNOT[x]));if(x==="gone")b.append(" ",el("button",{onclick:async()=>{const r=await fetch("/restore",{method:"POST",body:JSON.stringify({id:decodeURIComponent(B.slice(3))})}).catch(()=>0);if(!r||!r.ok)return;offline(false);dirty=true;flush(true)}},D("Vrati objavu|Bring it back")))}
  else if(was){if(dirty)flush();else say("")}};
const DR="nacrt:"+location.pathname,keep=()=>{try{localStorage.setItem(DR,JSON.stringify({S,rev,brandNow}))}catch{}},drop=()=>{try{localStorage.removeItem(DR)}catch{}};      // what could not be saved waits in the browser
async function flush(force){clearTimeout(timer);if(!dirty)return;if(saving){timer=setTimeout(flush,200);return}saving=true;dirty=false;let clash=false;
  try{const r=await fetch(B+"/state",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({...S,...(sameBrand()?{brand:null}:{}),_rev:force===true?undefined:rev})});
    if(r.status===409){dirty=clash=true}else if(r.status===404){dirty=true;say(D("Nije sačuvano|Not saved"),1);offline("gone")}else{if(!r.ok)throw 0;rev=(await r.json()).rev;brandNow=JSON.stringify(S.brand);drop();offline(false);if(!dirty)say(D("Sačuvano|Saved"))}}
  catch{dirty=true;keep();say(D("Nije sačuvano|Not saved"),1);offline(true)}saving=false;if(clash)ask2()}
/* The post was changed somewhere else (another window, Claude) */
async function reload(){let r;try{r=await fetch(B+"/state")}catch{offline(true);return false}if(!r.ok){offline(r.status===404?"gone":"broken");return false}offline(false);const n=await r.json();rev=n._rev;delete n._rev;if(S){hist.push(snap());fut=[]}S=n;dirty=false;drop();brandNow=JSON.stringify(S.brand);S.lang??="sr";S.format=FORMATS[S.format]?S.format:"4:5";cur=Math.min(cur,S.slides.length-1);sel=null;await loadBrandFonts();draw();return true}
function ask2(){const d=$("#dlg");if(d.open)return;say(D("Nije sačuvano|Not saved"),1);d.replaceChildren(el("h3",{},D("Objava je promenjena na drugom mestu|The post was changed somewhere else")),el("p",{},D("Menjana je u drugom prozoru ili ju je menjao Claude. Koju verziju čuvamo?|It was changed in another window or by Claude. Which version do we keep?")),
  el("div",{class:"end"},el("button",{class:"pri",onclick:()=>{d.close();flush(true)}},D("Moju, sa ovog ekrana|Mine, on this screen")),el("button",{onclick:async()=>{d.close();if(await reload())say(D("Učitana je druga verzija|The other version is loaded"));else say(D("Druga verzija ne može da se pročita, tvoja je još ovde|The other version cannot be read, yours is still here"),1)}},D("Onu drugu|The other one"))));d.showModal()}
async function send(f,kind){const r=await fetch(`${B}/upload?kind=${kind}&name=${encodeURIComponent(f.name)}`,{method:"POST",body:f}),j=await r.json();
  if(!r.ok){say(j.error==="type"?D("Ova vrsta fajla ne može. Sačuvaj sliku kao JPG ili PNG.|This file type does not work. Save the picture as JPG or PNG."):j.error==="big"?D("Fajl je prevelik. Najviše 80 MB.|The file is too big. 80 MB at most."):j.error==="picture"?D("Ova slika je oštećena ili nije slika. Probaj drugu, ili je sačuvaj ponovo kao JPG.|This picture is damaged or is not a picture. Try another one, or save it again as JPG."):j.error==="heic"?D("Ovu sliku sa iPhone-a ne mogu da pročitam. Sačuvaj je kao JPG.|This iPhone photo cannot be read. Save it as JPG."):kind==="brand"?D("Ovaj fajl ne može da se pročita. Probaj drugi PDF ili sliku strane sa bojama.|This file cannot be read. Try another PDF or a picture of the colour page."):j.error,1);throw 0}return j}
function pick(accept,fn,multi){const i=$("#file");i.accept=accept;i.multiple=!!multi;i.value="";i.onchange=async()=>{try{for(const f of i.files)await fn(f)}catch(e){if(e)offline(true)}};i.click()}

/* ---------- drawing ---------- */
function mini(st,i,w){const [W,H]=FORMATS[st.format],k=w/W,f=el("span",{class:"fr",style:`width:${w}px;height:${H*k}px`});f.innerHTML=slideHTML(st,i,{file});f.firstChild.style.transform=`scale(${k})`;return f}
const fitAll=r=>r.querySelectorAll(".s").forEach(fitSlide);
const withStyle=(st,s={})=>({...S,style:st.id,...s});
function draw(){
  const had=document.activeElement,box=had?.closest?.("section[id],#styles,#strip,#pals,#fonts,#props,#fmt,#own"),at=box?[...box.querySelectorAll("button,input,select")].indexOf(had):-1;
  document.documentElement.lang=S.lang;document.querySelectorAll("[data-t]").forEach(e=>e.textContent=D(T[e.dataset.t]));
  $("#name").value=S.name||unstar(S.slides[0].title||"").replace(/\n/g," ").trim().slice(0,40)||D("Moja objava|My post");$("#lang").textContent=S.lang==="en"?"SR":"EN";$("#export").textContent=D("Sačuvaj slike|Save images");
  const nk=4+(lockd.palette?0:2)+(lockd.font?0:1);$("#duel").innerHTML=D(`Levo ili desno<small>Klikni bolju verziju. Za ${nk} ${nk<5?"klika":"klikova"} imaš izgled.</small>|Left or right<small>Click the better one. ${nk} clicks and the look is done.</small>`);
  $("#mix").innerHTML=D("Iznenadi me<small>Nov stil, boje i slova odjednom.</small>|Surprise me<small>New style, colours and fonts at once.</small>");
  undoable();$("#undo").setAttribute("aria-label",D("Poništi|Undo"));$("#redo").setAttribute("aria-label",D("Ponovi|Redo"));
  $("#fmt").replaceChildren(...Object.keys(FORMATS).map(f=>el("button",{class:S.format===f?"on":"","aria-pressed":S.format===f,title:D({"4:5":"Objava, najčešći format|Post, the usual format","3:4":"Objava, malo viša|Post, a bit taller","1:1":"Kvadratna objava|Square post","9:16":"Stori|Story"}[f]),onclick:()=>change(()=>S.format=f)},f,f==="4:5"?el("small",{},D("objava|post")):f==="9:16"?el("small",{},D("stori|story")):null)));
  document.querySelectorAll(".lock").forEach(b=>{const l=b.dataset.l;b.textContent=lockd[l]?D("zaključano|locked"):D("zaključaj|lock");b.title=D("Zaključano „Levo ili desno” i „Iznenadi me” ne menjaju|When locked, “Left or right” and “Surprise me” leave it alone");b.className="lock"+(lockd[l]?" on":"");b.setAttribute("aria-pressed",lockd[l]);b.onclick=()=>{lockd[l]=!lockd[l];draw()}});
  $("#cap").value=S.caption||"";$("#copy").textContent=D("Kopiraj opis|Copy caption");
  pals();fonts();brand();props();light();stage();lib();book();
  if(at>=0){const n=document.getElementById(box.id)?.querySelectorAll("button,input,select")[at];if(n&&!document.activeElement?.closest?.("#slide"))n.focus({preventScroll:true})}
}
function light(){ // the thumbnails
  const ws=innerWidth>860?86:innerWidth>640?118:(innerWidth-50)/3;
  $("#styles").replaceChildren(...STYLES.map(st=>el("button",{class:"th"+(S.style===st.id?" on":""),"aria-pressed":S.style===st.id,onclick:()=>change(()=>S.style=st.id)},mini(withStyle(st),cur,ws),el("span",{},D(st.sr+"|"+st.en)))));
  const h=S.format==="1:1"?84:112,w=h*FORMATS[S.format][0]/FORMATS[S.format][1];
  $("#strip").replaceChildren(...S.slides.map((_,i)=>el("button",{class:"th"+(i===cur?" on":""),draggable:"true","aria-label":D("Slajd|Slide")+" "+(i+1),onclick:()=>{cur=i;sel=null;draw()},
    ondragstart:e=>e.dataTransfer.setData("text/plain",i),ondragover:e=>e.preventDefault(),ondrop:e=>{e.preventDefault();const a=+e.dataTransfer.getData("text/plain");if(!Number.isInteger(a)||a===i||!S.slides[a])return;change(()=>{const[x]=S.slides.splice(a,1);S.slides.splice(i,0,x);cur=i})}},mini(S,i,w),el("span",{},String(i+1)))),
    el("button",{class:"add",onclick:()=>change(()=>{S.slides.splice(cur+1,0,{layout:"text",title:"",body:""});cur++})},"+ "+D("slajd|slide")));
  fitAll($("#styles"));fitAll($("#strip"));
  warn();$("#strip").querySelectorAll(".pic img").forEach(i=>{if(!i.complete)i.onload=i.onerror=warn});
}
let K=1;
function stage(){
  const [W,H]=FORMATS[S.format],b=$("#stage").getBoundingClientRect();K=Math.min(b.width/W,b.height/H);
  const e=$("#slide");e.innerHTML=slideHTML(S,cur,{file,edit:true,show:shown});e.style.transform=`scale(${K})`;e.style.left=(b.width-W*K)/2+"px";e.style.top=(b.height-H*K)/2+"px";
  e.querySelectorAll(".fld").forEach(x=>x.dataset.ph=D(PH[x.dataset.f]||"Tekst|Text"));
  refit();bar();mark();e.querySelectorAll(".pic img").forEach(i=>{if(!i.complete)i.onload=i.onerror=()=>{refit();warn()}});
}
const warn=()=>[...$("#strip").querySelectorAll(".th")].forEach((b,i)=>S.slides[i]&&b.classList.toggle("warn",slideIssues(S,i,b.querySelector(".s")).length>0));
function refit(){const s=$("#slide .s");fitSlide(s);$("#issues").textContent=slideIssues(S,cur,s).map(x=>D(ISS[x])).join(" ")}

/* ---------- text ---------- */
const star=t=>t.replace(/\*/g,"\\*").replace(/\\$/,"\\\u200b"),unstar=t=>t.replace(/\\\*|\*/g,m=>m==="*"?"":"*");
const md=n=>[...n.childNodes].map(c=>c.nodeType===3?star(c.data.replace(/\u00a0/g," ")):c.nodeName==="BR"?"\n":c.nodeName==="EM"?(c.textContent.trim()?"*"+star(c.textContent.replace(/\u00a0/g," "))+"*":c.textContent):/^(DIV|P)$/.test(c.nodeName)?"\n"+md(c):md(c)).join("");
function getF(k){const s=S.slides[cur];let m;if(m=k.match(/^x(\d+)$/))return s.extra?.[m[1]]?.t;if(m=k.match(/^i(\d+)([ab]?)$/)){const v=String(s.items?.[m[1]]??"");if(!m[2])return v;const p=v.split("|");return m[2]==="a"?(p.length>1?p[0].trim():""):(p.length>1?p.slice(1).join("|").trim():v)}return s[k]}
function setF(k,v){const s=S.slides[cur];let m;if(m=k.match(/^x(\d+)$/)){s.extra[m[1]].t=v;return}if(m=k.match(/^i(\d+)([ab]?)$/)){if(!m[2])s.items[m[1]]=v;else{const a=m[2]==="a"?v:getF(`i${m[1]}a`),b=m[2]==="b"?v:getF(`i${m[1]}b`);s.items[m[1]]=a.replace(/\|/g,"/")+" | "+b}return}s[k]=v}
const node=k=>$(`#slide [data-f="${k}"]`);
let typing=null,tt;
$("#slide").addEventListener("focusin",e=>{const f=e.target.closest?.(".fld");if(!f)return;sel=f.dataset.f;typing=snap();mark();bar()});
$("#slide").addEventListener("input",e=>{const f=e.target.closest(".fld");if(!f)return;if(typing&&typing!==true){hist.push(typing);fut=[];typing=true;$("#undo").disabled=false}
  setF(f.dataset.f,md(f).replace(/\n$/,""));refit();mark();save();clearTimeout(tt);tt=setTimeout(light,350)});
$("#slide").addEventListener("paste",e=>{e.preventDefault();const f=e.target.closest?.(".fld")||e.target.parentElement?.closest(".fld"),t=(e.clipboardData.getData("text/plain")||"").replace(/\r/g,"").trim(),g=getSelection();if(!t||!f||!g.rangeCount)return;
  const r=g.getRangeAt(0),fr=document.createDocumentFragment();r.deleteContents();t.split("\n").forEach((x,i)=>{if(i)fr.append(document.createElement("br"));if(x)fr.append(x)});const last=fr.lastChild;r.insertNode(fr);r.setStartAfter(last);r.collapse(true);g.removeAllRanges();g.addRange(r);f.dispatchEvent(new Event("input",{bubbles:true}))});
$("#slide").addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();document.execCommand("insertLineBreak")}if(e.key==="Escape")e.target.blur()});
$("#stage").addEventListener("pointerdown",e=>{if(!e.target.closest(".fld")&&!e.target.closest("#grip")){e.preventDefault();if(document.activeElement?.closest("#slide"))document.activeElement.blur();sel=null;mark();bar()}});
function mark(){document.querySelectorAll("#slide .fld.sel").forEach(x=>x.classList.remove("sel"));const f=sel&&node(sel),g=$("#grip");g.hidden=!f;if(!f)return;f.classList.add("sel");
  const r=f.getBoundingClientRect(),b=$("#stage").getBoundingClientRect();g.style.left=Math.max(0,r.left-b.left-40)+"px";g.style.top=Math.max(0,r.top-b.top)+"px";g.title=D("Prevuci da pomeriš|Drag to move")}
const isX=k=>/^x\d+$/.test(k),X=k=>S.slides[cur].extra[+k.slice(1)];
function bar(){
  const b=$("#bar"),s=S.slides[cur],bt=(t,fn,on,lab)=>el("button",{class:on?"on":"","aria-label":lab,title:lab,onpointerdown:e=>e.preventDefault(),onclick:fn},t);
  if(!sel||!node(sel)){const miss=FIELDS.filter(k=>!s[k]&&!shown.includes(k));
    b.replaceChildren(el("span",{},D("Klikni tekst da ga menjaš.|Click any text to edit it.")),...miss.filter(k=>k!=="title").map(k=>bt("+ "+D(PN[k]),()=>{shown.push(k);stage();node(k)?.focus()},0,D(WHY[k]))),bt("+ "+D("Slobodan tekst|Free text"),()=>{change(()=>{(s.extra??=[]).push({t:"",x:120,y:140,s:1,h:1})});const k="x"+(S.slides[cur].extra.length-1);node(k)?.focus()}));return}
  const k=sel,x=isX(k)?X(k):null,z=x?+x.s||1:+(s.size?.[k]||1),al=x?x.a:s.align?.[k],co=x?x.c:s.color?.[k];
  const set=(o,v)=>change(()=>{const q=S.slides[cur];if(isX(k))X(k)[{size:"s",align:"a",color:"c"}[o]]=v;else(q[o]??={})[k]=v},1),go=(o,v)=>{set(o,v);stage()};
  b.replaceChildren(bt(D("Istakni|Highlight"),hl,0,D("Označi reč, pa klikni|Select a word, then click")),bt("A−",()=>go("size",Math.max(.4,+(z-.1).toFixed(2))),0,D("Manja slova|Smaller")),bt("A+",()=>go("size",Math.min(3,+(z+.1).toFixed(2))),0,D("Veća slova|Bigger")),
    ...[["left","⇤","Levo|Left"],["center","↔","Sredina|Centre"],["right","⇥","Desno|Right"]].map(([v,t,l])=>bt(t,()=>go("align",v),al===v,D(l))),bt(D("Boja|Colour"),()=>go("color",co==="acc"?"ink":"acc"),co==="acc"),
    x?bt(D("Obriši|Delete"),()=>{sel=null;change(()=>s.extra.splice(+k.slice(1),1))}):bt(D("Poništi izgled|Reset style"),()=>{change(()=>["size","pos","align","color"].forEach(o=>{if(S.slides[cur][o])delete S.slides[cur][o][k]}))}));
}
function hl(){const f=sel&&node(sel),g=getSelection();if(!f)return;if(!g.rangeCount||g.isCollapsed||!f.contains(g.anchorNode)||!f.contains(g.focusNode)){say(D("Prvo označi reč.|Select a word first."),1);return}
  const r=g.getRangeAt(0),a=document.createRange();a.selectNodeContents(f);a.setEnd(r.startContainer,r.startOffset);const plain=x=>{const d=document.createElement("div");d.append(x.cloneContents());return unstar(md(d))};
  const p=plain(a),t=plain(r),all=getF(sel);let n=0,o="",st=false,done=false;const L=t.length-t.trimStart().length,from=p.length+L,to=from+t.trim().length,m=[];
  for(const c of all.match(/\\\*|[\s\S]/g)||[]){if(c==="*")st=!st;else m.push([c,st])}const every=m.slice(from,to).every(x=>x[1]);for(let i=from;i<to&&i<m.length;i++)m[i][1]=!every;
  st=false;for(const[c,h]of m){const w=h&&c!=="\n";if(w!==st){o+="*";st=w}o+=c}if(st)o+="*";change(()=>setF(sel,o),1);stage();node(sel)?.focus()}

/* ---------- moving text and pictures ---------- */
const guides=(x,y)=>{document.querySelectorAll(".gd").forEach(g=>g.remove());const s=$("#slide .s"),[W,H]=FORMATS[S.format];if(x)s.append(el("i",{class:"gd",style:`left:${W/2-1.5}px;top:0;width:3px;height:${H}px`}));if(y)s.append(el("i",{class:"gd",style:`top:${H/2-1.5}px;left:0;height:3px;width:${W}px`}))};
$("#grip").addEventListener("pointerdown",e=>{e.preventDefault();const g=$("#grip"),k=sel,f=node(k),s=S.slides[cur],before=snap(),x0=e.clientX,y0=e.clientY,p0=isX(k)?[+X(k).x||0,+X(k).y||0]:[...(s.pos?.[k]||[0,0])],R=$("#slide .s").getBoundingClientRect(),r0=f.getBoundingClientRect();let mv=false;g.setPointerCapture(e.pointerId);
  g.onpointermove=v=>{let dx=(v.clientX-x0)/K,dy=(v.clientY-y0)/K;mv=mv||Math.abs(dx)+Math.abs(dy)>4;if(!mv)return;const cx=(r0.left+r0.width/2-R.left)/K+dx-R.width/K/2,cy=(r0.top+r0.height/2-R.top)/K+dy-R.height/K/2,sx=Math.abs(cx)<14,sy=Math.abs(cy)<14;if(sx)dx-=cx;if(sy)dy-=cy;
    const p=[Math.round(p0[0]+dx),Math.round(p0[1]+dy)];if(isX(k)){X(k).x=p[0];X(k).y=p[1]}else(s.pos??={})[k]=p;f.style.left=p[0]+"px";f.style.top=p[1]+"px";guides(sx,sy);mark()};
  g.onpointerup=g.onpointercancel=()=>{g.onpointermove=g.onpointerup=g.onpointercancel=null;guides();if(!mv)return;hist.push(before);fut=[];$("#undo").disabled=false;save();light();refit()}});
$("#slide").addEventListener("pointerdown",e=>{const p=e.target.closest(".pic");if(!p)return;e.preventDefault();const s=S.slides[cur],m=s.img,im=p.querySelector("img"),before=snap(),x0=e.clientX,y0=e.clientY,a=+(m.x??50),b=+(m.y??50),r=p.getBoundingClientRect();let mv=false;p.setPointerCapture(e.pointerId);
  const nr=im.naturalWidth/im.naturalHeight,br=r.width/r.height;
  p.onpointermove=v=>{if(!mv&&m.mode!=="cut"&&(+m.z||1)<1.05&&Math.abs(nr/br-1)<.06){m.z=1.2;im.style.transform="scale(1.2)"}mv=true;m.x=Math.round(Math.max(0,Math.min(100,a-(v.clientX-x0)/r.width*100)));m.y=Math.round(Math.max(0,Math.min(100,b-(v.clientY-y0)/r.height*100)));im.style.objectPosition=im.style.transformOrigin=`${m.x}% ${m.y}%`};
  p.onpointerup=p.onpointercancel=()=>{p.onpointermove=p.onpointerup=p.onpointercancel=null;if(mv){hist.push(before);fut=[];undoable();save();light()}}});
async function setImage(f){const on=S.slides[cur],j=await send(f,"image");change(()=>{const s=S.slides.includes(on)?on:S.slides[cur];s.img={mode:s.img?.mode||"full",x:50,y:50,z:1,src:j.name}})}
addEventListener("dragover",e=>e.preventDefault());addEventListener("drop",e=>{const f=e.dataTransfer.files?.[0];if(!f)return;e.preventDefault();f.type.startsWith("image/")?setImage(f):addBrand(f)});

/* ---------- colours, fonts, brand ---------- */
function pals(){
  const l=[...(S.brand?.palette?[{id:"brand",n:D("Moj brend|My brand"),c:S.brand.palette}]:[]),...PALETTES],p=paletteOf(S);
  $("#pals").replaceChildren(...l.map(x=>el("button",{class:"pal"+(S.palette===x.id?" on":""),"aria-pressed":S.palette===x.id,onclick:()=>change(()=>S.palette=x.id)},el("i",{},...x.c.map(c=>el("b",{style:`background:${c}`}))),el("span",{},x.n))));
  const names=["Pozadina|Ground","Tekst|Text","Glavna|Main","Druga|Second"];
  $("#own").replaceChildren(...names.map((n,i)=>{const q=el("input",{type:"color",value:p[i].toLowerCase()});q.oninput=()=>{const c=[...paletteOf(S)];c[i]=q.value;if(!q.d){hist.push(snap());fut=[];q.d=1}S.palette=c;stage();save()};q.onchange=()=>{q.d=0;draw()};return el("label",{},q,D(n))}),
    el("button",{onclick:()=>pick("image/*",fromPhoto)},D("Boje sa fotografije|Colours from a photo")));
}
async function fromPhoto(f){let b;try{b=await createImageBitmap(f)}catch{return say(D("Ova slika ne može da se pročita.|This picture cannot be read."),1)}
  const n=70,c=el("canvas",{width:n,height:n}),g=c.getContext("2d");g.drawImage(b,0,0,n,n);const d=g.getImageData(0,0,n,n).data,m={};
  for(let i=0;i<d.length;i+=4){const k=[d[i]>>4,d[i+1]>>4,d[i+2]>>4].join();const o=m[k]??=[0,0,0,0];o[0]+=d[i];o[1]+=d[i+1];o[2]+=d[i+2];o[3]++}
  const L=Object.values(m).filter(o=>o[3]>4).map(o=>{const v=o.slice(0,3).map(x=>x/o[3]),mx=Math.max(...v),mn=Math.min(...v),d=mx-mn;let h=0;if(d)h=mx===v[0]?((v[1]-v[2])/d+6)%6:mx===v[1]?(v[2]-v[0])/d+2:(v[0]-v[1])/d+4;return{hex:"#"+v.map(x=>Math.round(x).toString(16).padStart(2,"0")).join(""),l:(mx+mn)/510,s:d/255,h:h*60,n:o[3]}});
  const li=L.reduce((a,b)=>b.l>a.l?b:a),da=L.reduce((a,b)=>b.l<a.l?b:a),sc=o=>o.s*Math.log(o.n+2),ac=L.reduce((a,b)=>sc(b)>sc(a)?b:a),df=(a,b)=>{const x=Math.abs(a-b);return Math.min(x,360-x)},a2=L.reduce((a,b)=>sc(b)*(.25+df(b.h,ac.h)/90)>sc(a)*(.25+df(a.h,ac.h)/90)?b:a);
  change(()=>S.palette=[li.l>.84?li.hex:mix(li.hex,"#ffffff",.8),da.l<.2?da.hex:mix(da.hex,"#000000",.75),ac.hex,a2.hex])}
function fonts(){
  const l=[...(S.brand?.fonts?[{id:"brand",n:D("Moj brend|My brand"),h:S.brand.fonts.head,w:700}]:[]),...FONTS],need=/[\u0400-\u04FF]/.test(JSON.stringify(S.slides));
  $("#fonts").replaceChildren(...l.map(x=>el("button",{class:"ft1"+(S.font===x.id?" on":""),"aria-pressed":S.font===x.id,onclick:()=>change(()=>S.font=x.id)},el("b",{style:`font-family:'${x.h.replace(/'/g,"")}';font-weight:${x.w};text-transform:${x.u?"uppercase":"none"}`},need&&x.cyr?"Šta Ђ":"Šta ž"),el("small",{},x.n+(need&&!x.cyr&&x.id!=="brand"?D(" (nema ćirilicu)| (no Cyrillic)"):"")))));
}
async function loadBrandFonts(){await prepLogo(S,file);await prepPics(S,file);for(const F of brandFaces(S,file)){try{await F.load();document.fonts.add(F)}catch{say(D("Font ne može da se učita: |The font cannot be loaded: ")+F.family,1)}}}
function useBrand(){if(S.brand.palette)S.palette="brand";if(S.brand.fonts)S.font="brand";if(byId(STYLES,S.brand.style))S.style=S.brand.style;if(S.brand.handle)S.handle=S.brand.handle;if("logo_on" in S.brand)S.logo=S.brand.logo_on;lockd={palette:!!S.brand.palette,font:!!S.brand.fonts}}
async function addBrand(f){await flush();say(D("Čitam brend knjigu…|Reading the brand book…"));const j=await send(f,"brand");hist.push(snap());fut=[];S.brand=j.brand;await loadBrandFonts();useBrand();draw();save()}
function brand(){
  const b=S.brand,bx=el("div",{class:"bx"+(b?" has":"")}),up=(t)=>el("button",{onclick:()=>pick(".pdf,.ttf,.otf,.woff,.woff2,image/*",addBrand,1)},t),lg=el("button",{onclick:()=>pick("image/*",async f=>{const j=await send(f,"logo");await prepLogo({brand:{logo:j.name}},file);change(()=>{S.brand={...(S.brand||{colors:[],files:[]}),logo:j.name}})})},b?.logo?D("Promeni logo|Change logo"):D("Dodaj logo|Add logo"));
  bx.append(el("h2",{},D("Moj brend|My brand"),b?.logo?el("img",{src:file(b.logo),alt:"Logo"}):""));
  if(!b)bx.append(el("p",{},D("Ubaci brend knjigu (PDF ili sliku) ili svoj font. Boje i slova se podese sami.|Add your brand book (PDF or picture) or your font. Colours and fonts set themselves.")),el("div",{class:"row"},up(D("Ubaci brend knjigu|Add brand book")),lg));
  else{if(b.colors?.length)bx.append(el("div",{class:"dots"},...b.colors.slice(0,8).map(c=>el("i",{style:`background:${hexOk(c)?c:"#fff"}`,title:c}))));
    if(b.fonts)bx.append(el("p",{},[...new Set([b.fonts.head,b.fonts.body])].join(" + ")));
    if(b.missing?.length)bx.append(el("p",{},D("U knjizi je |The book uses ")+b.missing.join(", ")+D(". Dok ne ubaciš taj font, stoji najsličniji.|. Until you add that font, the closest one is used.")));
    bx.append(el("div",{class:"row"},el("button",{class:"pri",disabled:!(b.palette||b.fonts),onclick:()=>change(useBrand)},D("Primeni brend|Use my brand")),up(D("Dodaj fajl|Add file")),lg))}
  $("#brand").replaceChildren(bx);
}

/* ---------- the brand book: its post templates and rules ---------- */
const bi=t=>typeof t==="string"?t:t?.[S.lang==="en"?"en":"sr"]||t?.sr||t?.en||"";
function book(){
  const K=$("#book"),b=LIB.book,ts=b?.templates||[],rs=b?.rules||[],was=K.querySelector("details")?.open;K.hidden=!ts.length&&!rs.length;if(K.hidden)return;
  const A={always:"Uvek|Always",posts:"Objave|Posts",text_on_image:"Tekst na slici|Text on the picture",voice:"Ton|Voice"};
  const add=async t=>{const s=JSON.parse(JSON.stringify(t.start||{layout:"text",title:bi(t.name),body:bi(t.needs)}));
    if(s.img?.src){const r=await post("/use",{file:s.img.src});if(r.ok)s.img.src=(await r.json()).name;else delete s.img;await prepPics({slides:[s]},file)}
    change(()=>{S.slides.splice(cur+1,0,s);cur++;sel=null})};
  K.replaceChildren(el("h2",{},"Brand book"),...(ts.length?[el("p",{class:"hint"},D("Šabloni brenda. Klik dodaje slajd po šablonu.|The brand's templates. A click adds a slide made from it.")),
    el("div",{class:"tpl"},...ts.map(t=>el("button",{title:[bi(t.use),bi(t.needs)].filter(Boolean).join("\n"),onclick:()=>add(t)},t.pic?el("img",{src:`${B}/t/${encodeURIComponent(t.pic)}`,alt:"",loading:"lazy"}):"",el("span",{},bi(t.name)))))]:[]),
    rs.length?el("details",{open:!!was},el("summary",{},D("Pravila|Rules")+` (${rs.length})`),...Object.keys(A).filter(a=>rs.some(r=>r.area===a)).flatMap(a=>[el("b",{},D(A[a])),el("ul",{},...rs.filter(r=>r.area===a).map(r=>el("li",{},bi(r.text))))])):"");
}

/* ---------- picture catalogue ---------- */
let libIdea="",LIB={pics:[],requests:[]},libKey="",group="",ask="",askCut=true,askOpen=true,fresh=new Set();
const post=async(u,d)=>{try{return await fetch(B+u,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(d)})}catch{offline(true);return{ok:false,json:async()=>({})}}};
const busy=()=>dirty||saving||$("#dlg").open||/^(TEXTAREA|INPUT)$/.test(document.activeElement?.nodeName)||document.activeElement?.isContentEditable;
async function loadLib(){try{const at=rev;let r;try{r=await fetch(B+"/lib")}catch{return offline(true)}if(!r.ok)return offline(r.status===404?"gone":"off");if(down==="off"||down==="gone")offline(false);const now=r.headers.get("X-Rev");if(now&&rev&&at===rev&&now!==rev&&!busy()){if(await reload())say(D("Učitana je nova verzija objave|The new version of the post is loaded"))}
  const t=await r.text();if(t===libKey)return;const first=!libKey,old=new Set(LIB.pics.map(x=>x.file));libKey=t;LIB=JSON.parse(t);
  if(!first){const n=LIB.pics.filter(x=>!old.has(x.file));n.forEach(x=>fresh.add(x.file));if(n.length){group="";say(D("Nova slika je u katalogu|A new picture is in the catalogue"))}}
  if(S){lib();book()}}catch{}}
/* a drawing with see-through corners stands cut out, a photo fills the slide */
async function isCut(src){try{const i=await loadPic(src);const c=el("canvas",{width:40,height:40}),g=c.getContext("2d");g.drawImage(i,0,0,40,40);const d=g.getImageData(0,0,40,40).data;return[0,39,1560,1599].filter(p=>d[p*4+3]<20).length>1}catch{return false}}
async function usePic(x){const r=await post("/use",{file:x.file}),j=await r.json();if(!r.ok)return say(D("Slika nije pronađena.|The picture was not found."),1);const fp=PICS[file(j.name)]=await flatPic(file(j.name)),cut=await isCut(file(j.name))||!!fp;fresh.delete(x.file);
  change(()=>{const s=S.slides[cur],m=s.img?.mode;if(PICS[file(j.name)]?.c)delete s.ground;s.img={mode:cut?"cut":m&&m!=="cut"?m:"full",x:50,y:50,z:1,src:j.name};
    const U=file(j.name);if(cut&&melt(U,colorsOf(S,cur,PICS[U]?.c).bg)>=.45){delete s.ground;const t=[0,1,2].map(v=>{s.tone=v;return[melt(U,colorsOf(S,cur).bg),v]}).sort((a,b)=>a[0]-b[0])[0];s.tone=t[1]}})}      // the drawing must not disappear in the ground
const forClaude=()=>D("Napravi slike koje sam tražio u editoru za Instagram objave.|Make the pictures I asked for in the Instagram post editor.");
async function copyAsk(){try{await navigator.clipboard.writeText(forClaude());say(D("Kopirano. Nalepi u razgovor sa Claude-om.|Copied. Paste it into the chat with Claude."))}catch{say(D("Napiši Claude-u: |Write to Claude: ")+forClaude(),1)}}
function lib(){
  const L=$("#lib"),a=$("#all");a.hidden=!LIB.many;a.textContent=D("Sve objave|All posts");L.hidden=!LIB.has;if(!LIB.has||L.contains(document.activeElement)&&document.activeElement.nodeName==="TEXTAREA")return;
  const G={"Proizvodi":"Proizvodi|Products","Ljudi":"Ljudi|People","Prostor":"Prostor|Space","Iz brenda":"Iz brenda|From the brand","Nove slike":"Nove slike|New pictures","Moje slike":"Moje slike|My pictures"};
  const gs=[...new Set(LIB.pics.map(x=>x.group||"Moje slike"))];if(!gs.includes(group))group="";const ps=LIB.pics.filter(x=>!group||(x.group||"Moje slike")===group).sort((p,q)=>(q.at||0)-(p.at||0)||p.title.localeCompare(q.title));
  const sel=el("select",{"aria-label":D("Grupa slika|Picture group"),onchange:()=>{group=sel.value;lib()}},el("option",{value:""},D("Sve slike|All pictures")+` (${LIB.pics.length})`),...gs.map(g=>el("option",{value:g,selected:g===group},D(G[g]||g))));
  const idea=typeof S.slides[cur]?.idea==="string"?S.slides[cur].idea.trim():"";libIdea=idea;
  const tx=el("textarea",{rows:3,placeholder:D("npr. tegla sa paprikama, spreda|e.g. a jar of peppers, from the front"),"aria-label":D("Opiši novu sliku|Describe the new picture")});tx.value=ask;tx.oninput=()=>{ask=tx.value;go.disabled=!ask.trim()};
  const go=el("button",{class:"pri",disabled:!ask.trim(),onclick:async()=>{const r=await post("/request",{text:ask,cut:askCut,slide:cur+1,format:S.format});if(!r.ok)return say(D("Zahtev nije sačuvan.|The request was not saved."),1);ask="";await loadLib();copyAsk()}},D("Zatraži od Claude-a|Ask Claude"));
  const ck=el("input",{type:"checkbox"});ck.checked=askCut;ck.onchange=()=>askCut=ck.checked;
  L.replaceChildren(el("h2",{},D("Slike brenda|Brand pictures"),el("button",{class:"lock",onclick:()=>pick("image/*",async f=>{await send(f,"lib");await loadLib()},1)},D("dodaj svoju|add yours"))),
    ...(LIB.pics.length?[gs.length>1?sel:"",el("div",{class:"pics"},...ps.map(x=>el("button",{class:fresh.has(x.file)?"new":"",title:x.title,"aria-label":D("Stavi na slajd: |Put on the slide: ")+x.title,onclick:()=>usePic(x)},el("img",{src:`${B}/l/${encodeURIComponent(x.file)}`,alt:"",loading:"lazy"}))))]:[el("p",{class:"hint"},D("Još nema slika. Dodaj svoju ili zatraži novu.|No pictures yet. Add yours or ask for a new one."))]),
    el("details",{class:"ask",open:askOpen,ontoggle:e=>{askOpen=e.target.open}},el("summary",{},D("Nova slika|New picture")),
      idea?el("button",{class:"idea",onclick:()=>{ask=idea;lib()}},el("b",{},D("Ideja za ovaj slajd|Idea for this slide")),idea):"",tx,el("label",{class:"ck"},ck,D("Isečen crtež, bez pozadine|Cut-out, no background")),go,
      el("p",{class:"hint"},D("Claude je pravi preko tvog fal ili ElevenLabs naloga. Prvo ti kaže cenu.|Claude makes it with your fal or ElevenLabs account. It tells you the price first.")),
      ...LIB.requests.map(x=>el("div",{class:"req"},el("span",{},x.text),el("button",{"aria-label":D("Otkaži zahtev|Cancel the request"),onclick:async()=>{await post("/unrequest",{id:x.id});loadLib()}},"×"))),
      LIB.requests.length?el("button",{onclick:copyAsk},D("Kopiraj poruku za Claude|Copy the message for Claude")):""));
}
setInterval(()=>{if(!document.hidden)loadLib()},3000);

/* ---------- this slide ---------- */
function props(){
  if((S.slides[cur]?.idea||"").trim()!==libIdea)lib();
  const s=S.slides[cur],P=$("#props"),seg=(o,v,fn)=>el("div",{class:"seg"},...o.map(([k,t])=>el("button",{class:v===k?"on":"","aria-pressed":v===k,onclick:()=>fn(k)},t))),lab=t=>el("label",{},t);
  const L=el("select",{"aria-label":D("Vrsta slajda|Kind of slide"),onchange:()=>change(()=>{const q=S.slides[cur];q.layout=L.value;if(/list|compare/.test(L.value)&&!q.items?.length)q.items=L.value==="list"?["","",""]:[D("Pre|Before")+" | ",D("Posle|After")+" | "]})},...LAYOUTS.map(([k,a,b])=>el("option",{value:k,selected:s.layout===k},D(a+"|"+b))));
  P.replaceChildren(lab(D("Vrsta slajda|Kind of slide")),L);
  if(s.layout==="list")P.append(el("div",{class:"row",style:"margin-top:6px"},el("button",{onclick:()=>change(()=>(s.items??=[]).push(""))},D("+ stavka|+ item")),el("button",{disabled:!(s.items?.length>1),onclick:()=>change(()=>s.items.pop())},D("− stavka|− item"))));
  P.append(lab(D("Pozadina|Ground")),seg([["auto","Auto"],[0,D("Svetla|Base")],[1,D("Boja|Colour")],[2,D("Tamna|Dark")]],s.tone??"auto",v=>change(()=>{delete s.ground;if(v==="auto")delete s.tone;else s.tone=v})),(S.brand?.colors||[]).some(hexOk)&&S.palette==="brand"?el("div",{class:"dots"},...S.brand.colors.filter(hexOk).slice(0,8).map(c=>el("button",{class:s.ground===c?"on":"",style:`background:${c}`,title:c,"aria-label":D("Podloga |Ground ")+c,"aria-pressed":s.ground===c,onclick:()=>change(()=>{if(s.ground===c)delete s.ground;else s.ground=c})}))):"",lab(D("Fotografija|Photo")),el("div",{class:"row"},el("button",{onclick:()=>pick("image/*,.heic,.heif",setImage)},s.img?.src?D("Zameni|Replace"):D("Dodaj fotografiju|Add a photo")),s.img?.src?el("button",{onclick:()=>change(()=>delete s.img)},D("Ukloni|Remove")):null));
  if(s.img?.src){const z=el("input",{type:"range",min:1,max:3,step:.02,value:s.img.z||1,"aria-label":D("Zum|Zoom")});let b;z.oninput=()=>{b??=snap();s.img.z=+z.value;const i=$("#slide .pic img");if(i)i.style.transform=`scale(${z.value})`};z.onchange=()=>{hist.push(b);fut=[];undoable();b=null;light();save()};
    P.append(lab(D("Gde stoji|Where it sits")),seg([["full",D("Ceo slajd|Full")],["top",D("Gore|Top")],["card",D("U okviru|Card")],["cut",D("Bez pozadine|Cut-out")]],s.img.mode||"full",async v=>{if(v==="cut")PICS[file(s.img.src)]??=await flatPic(file(s.img.src));change(()=>s.img.mode=v)}),lab(D("Zum (prevuci sliku da je pomeriš)|Zoom (drag the photo to move it)")),z)}
  const ck=(t,k)=>{const c=el("input",{type:"checkbox"});c.checked=S[k]!==false;c.onchange=()=>change(()=>S[k]=c.checked);return el("label",{class:"ck"},c,t)},h=el("input",{type:"text",value:S.handle||"","aria-label":D("Ime profila|Handle")});h.oninput=e=>{typed(e,v=>S.handle=v);stage()};h.onchange=()=>light();
  P.append(lab(D("Ime profila (na svim slajdovima)|Handle (on every slide)")),h,ck(D("Broj slajda|Slide number"),"nums"),S.style===S.brand?.style&&brandLook(S)?.arrow===false?"":ck(D("Strelica za dalje|Swipe arrow"),"arrow"),
    S.brand?.logo?lab(D("Logo|Logo")):"",S.brand?.logo?seg([["all",D("Na svakom|Every slide")],["end",D("Na kraju|Last only")],["no",D("Bez|None")]],S.logo===false?"no":S.logo==="end"?"end":"all",v=>change(()=>{if(v==="all")delete S.logo;else S.logo=v==="end"?"end":false})):"",
    el("div",{class:"row",style:"margin-top:12px"},el("button",{disabled:!cur,"aria-label":D("Pomeri levo|Move left"),onclick:()=>change(()=>{[S.slides[cur-1],S.slides[cur]]=[S.slides[cur],S.slides[cur-1]];cur--})},"←"),el("button",{disabled:cur===S.slides.length-1,"aria-label":D("Pomeri desno|Move right"),onclick:()=>change(()=>{[S.slides[cur+1],S.slides[cur]]=[S.slides[cur],S.slides[cur+1]];cur++})},"→"),
      el("button",{onclick:()=>change(()=>{S.slides.splice(cur+1,0,JSON.parse(JSON.stringify(s)));cur++})},D("Dupliraj|Duplicate")),el("button",{disabled:S.slides.length<2,onclick:()=>{sel=null;change(()=>S.slides.splice(cur,1))}},D("Obriši|Delete"))));
}

/* ---------- quick choosing ---------- */
const rnd=(a,not)=>{const l=a.filter(x=>!not.includes(x.id));return l[Math.floor(Math.random()*l.length)]||a[0]};
const look=()=>({style:S.style,palette:S.palette,font:S.font});
$("#mix").onclick=()=>change(()=>{const st=rnd(STYLES,[S.style]);S.style=st.id;if(!lockd.palette)S.palette=rnd(PALETTES,[S.palette]).id;if(!lockd.font)S.font=rnd(FONTS,[S.font]).id});
let dk=null;
$("#duel").onclick=()=>{
  const plan=["style","style","style","style",...(lockd.palette?[]:["palette","palette"]),...(lockd.font?[]:["font"])],seen={style:[S.style],palette:[S.palette],font:[S.font]};let champ=look(),n=0;const d=$("#dlg");
  const round=()=>{
    if(n>=plan.length)return end();const k=plan[n],pool={style:STYLES,palette:PALETTES,font:FONTS}[k],c=rnd(pool,[...seen[k],champ[k]]);seen[k].push(c.id);
    const other={...champ,[k]:c.id};if(k==="style"){if(!lockd.palette)other.palette=c.p;if(!lockd.font)other.font=c.f}
    const two=Math.random()<.5?[champ,other]:[other,champ],[W,H]=FORMATS[S.format],w=Math.min((Math.min(innerWidth*.96,960)-70)/2,(innerHeight-235)*W/H);
    const name=l=>k==="style"?D(byId(STYLES,l.style).sr+"|"+byId(STYLES,l.style).en):k==="palette"?(byId(PALETTES,l.palette)?.n||D("Tvoje boje|Your colours")):(byId(FONTS,l.font)?.n||D("Tvoja slova|Your font"));
    const take=l=>{champ=l;n++;round()};
    d.replaceChildren(el("h3",{},D("Koja je bolja?|Which one is better?")),el("p",{},`${n+1} / ${plan.length} · ${D({style:"stil|style",palette:"boje|colours",font:"slova|fonts"}[k])}`),el("div",{class:"vs"},...two.map(l=>el("button",{onclick:()=>take(l)},mini({...S,...l},cur,w),el("span",{},name(l))))),
      el("div",{class:"end"},el("button",{onclick:round},D("Nijedna, daj drugu|Neither, show another")),el("button",{onclick:end},D("Zadrži poslednji izbor|Keep my last choice")),el("button",{onclick:()=>d.close()},D("Odustani|Cancel"))));
    fitAll(d);dk=e=>{if(e.key==="ArrowLeft")take(two[0]);if(e.key==="ArrowRight")take(two[1])}};
  const end=()=>{d.close();change(()=>Object.assign(S,champ))};d.showModal();round()};
$("#dlg").onclose=()=>dk=null;

/* ---------- saving images ---------- */
$("#export").onclick=async()=>{const b=$("#export");b.disabled=true;b.textContent=D("Pravim slike…|Making images…");await flush();if(dirty){b.disabled=false;b.textContent=D("Sačuvaj slike|Save images");return}
  const none=S.slides.findIndex(s=>!s.img?.src&&!(s.extra||[]).length&&![s.title,s.body,s.kicker,...(s.items||[])].join("").trim());if(none>=0){cur=none;sel=null;draw();b.disabled=false;return say(D("Ovaj slajd je prazan. Napiši naslov ili ga obriši.|This slide is empty. Write a title or delete it."),1)}
  await Promise.all([...$("#strip").querySelectorAll("img")].map(i=>i.complete||new Promise(r=>{i.addEventListener("load",r);i.addEventListener("error",r)})));warn();const iss=[...$("#strip").querySelectorAll(".th")].map((b,i)=>S.slides[i]?slideIssues(S,i,b.querySelector(".s")):[]),lost=iss.findIndex(x=>x.includes("picture"));
  if(lost>=0){cur=lost;sel=null;draw();b.disabled=false;return say(D("Na ovom slajdu nedostaje slika. Dodaj je ponovo ili je ukloni.|The picture on this slide is missing. Add it again or remove it."),1)}
  try{const r=await fetch(B+"/export",{method:"POST"}),j=await r.json();if(!r.ok)throw new Error(j.error);const d=$("#dlg"),t=Date.now(),im=j.files.filter(x=>x.endsWith(".png"));
    const a=el("a",{href:`${B}/f/export/objava.zip?${t}`,download:(S.name||"objava").replace(/[^\p{L}\d -]/gu,"")+".zip"});a.append(el("button",{class:"pri"},D("Preuzmi sve (ZIP)|Download all (ZIP)")));
    d.replaceChildren(el("h3",{},D("Slike su gotove|The images are ready")),el("p",{},D("Objavi ih redom kojim su označene. Klik na sliku preuzima samo nju.|Post them in the numbered order. A click on a picture downloads only that one.")),...iss.flatMap((x,i)=>x.length?[el("p",{class:"path warnp"},`${D("Slajd|Slide")} ${i+1}: `+x.map(k=>D(ISS[k])).join(" "))]:[]),el("div",{class:"ex"},...im.map(x=>el("a",{href:`${B}/f/export/${x}?${t}`,download:x,title:x},el("img",{src:`${B}/f/export/${x}?${t}`,alt:x})))),el("p",{class:"path"},j.folder||""),el("div",{class:"end"},a,el("button",{onclick:()=>post("/reveal",{})},D("Otvori folder|Open the folder")),S.caption?el("button",{onclick:async e=>{await $("#copy").onclick();e.target.textContent=D("Opis je kopiran|Caption copied")}},D("Kopiraj opis|Copy caption")):"",el("button",{onclick:()=>d.close()},D("Zatvori|Close"))));d.showModal()}
  catch(e){say(D("Slike nisu napravljene: |No images made: ")+e.message,1)}b.disabled=false;b.textContent=D("Sačuvaj slike|Save images")};

$("#undo").onclick=()=>step(hist,fut);$("#redo").onclick=()=>step(fut,hist);$("#lang").onclick=()=>change(()=>S.lang=S.lang==="en"?"sr":"en");
$("#name").oninput=e=>typed(e,v=>S.name=v);let capT=0,capE=null;const typed=(e,fn)=>{if(!capT||capE!==e.target){hist.push(snap());fut=[];undoable()}capE=e.target;clearTimeout(capT);capT=setTimeout(()=>capT=0,1500);fn(e.target.value);save()};
$("#cap").oninput=e=>typed(e,v=>S.caption=v);$("#copy").onclick=async()=>{try{await navigator.clipboard.writeText(S.caption||"");say(D("Opis je kopiran|Caption copied"))}catch{$("#cap").select();say(D("Označeno, pritisni Cmd+C|Selected, press Cmd+C"))}};
addEventListener("keydown",e=>{if(dk&&/^Arrow/.test(e.key)){e.preventDefault();return dk(e)}const f=/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.nodeName)||e.target.isContentEditable;
  if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==="z"&&!/^(INPUT|TEXTAREA)$/.test(e.target.nodeName)){e.preventDefault();typing=null;e.shiftKey?step(fut,hist):step(hist,fut)}
  else if(!f&&!$("#dlg").open&&(e.key==="ArrowLeft"||e.key==="ArrowRight")){cur=Math.max(0,Math.min(S.slides.length-1,cur+(e.key==="ArrowLeft"?-1:1)));sel=null;draw()}});
let sz="",ready=false;new ResizeObserver(()=>{if(!ready)return;const b=$("#stage"),k=b.clientWidth+"x"+b.clientHeight;if(!S||k===sz||b.contains(document.activeElement))return;sz=k;stage()}).observe($("#stage"));
let rs;addEventListener("resize",()=>{clearTimeout(rs);rs=setTimeout(()=>{if(ready){stage();light()}},120)});
addEventListener("beforeunload",e=>{if(dirty){flush();e.preventDefault()}});
(async()=>{const first=await fetch(B+"/state");if(!first.ok){S={lang:navigator.language.startsWith("en")?"en":"sr"};document.querySelector("header").innerHTML='<a href="/" id="all">'+D("Sve objave|All posts")+"</a>";$("main").replaceChildren();offline(first.status===404?"gone":"broken");if(first.status===404)$("#down").textContent=D("Ova objava ne postoji ili je obrisana.|This post does not exist or was deleted.");setInterval(async()=>{const r=await fetch(B+"/state").catch(()=>0);if(r&&r.ok)location.reload()},3000);return}
  S=await first.json();let left;try{left=JSON.parse(localStorage.getItem(DR))}catch{}
rev=S._rev;delete S._rev;brandNow=JSON.stringify(S.brand);if(left?.S?.slides?.length){const br=S.brand;S={...left.S,brand:br};rev=left.rev;dirty=true}S.lang??="sr";S.format=FORMATS[S.format]?S.format:"4:5";if(S.brand){lockd.palette=S.palette==="brand";lockd.font=S.font==="brand"}await loadBrandFonts();
  await Promise.all(FONTS.flatMap(f=>[`${f.w} 40px '${f.h}'`,`400 40px '${f.b}'`,`600 40px '${f.b}'`]).map(x=>document.fonts.load(x,"aščćžđ").catch(()=>0)));ready=true;draw();say("");if(dirty)flush();loadLib()})();
$("#all").addEventListener("click",e=>{if(down==="off"){e.preventDefault();keep()}});
