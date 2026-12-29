/* Slides: styles, palettes, fonts, and the one function that draws a slide.
   Used by the editor (editor.html) and by the export page (render.html), so what you see is what is saved. */
const FORMATS={"4:5":[1080,1350],"3:4":[1080,1440],"1:1":[1080,1080],"9:16":[1080,1920]};
/* h = title font, b = text font, w = title weight, f = size factor (narrow fonts bigger, wide ones smaller), u = capitals, cyr = has Cyrillic */
const FONTS=[
 {id:"inter",n:"Inter",h:"Inter",b:"Inter",w:800,f:.94,ls:"-.035em",lh:1.04,cyr:1},
 {id:"bebas",n:"Bebas Neue",h:"Bebas Neue",b:"Inter",w:400,f:1.36,ls:"0",lh:.95,u:1},
 {id:"anton",n:"Anton",h:"Anton",b:"Manrope",w:400,f:1.12,ls:"0",lh:1.12,u:1},
 {id:"playfair",n:"Playfair",h:"Playfair Display",b:"Lora",w:700,f:.98,ls:"-.015em",lh:1.1,cyr:1},
 {id:"dmserif",n:"DM Serif",h:"DM Serif Display",b:"Manrope",w:400,f:1.03,ls:"-.01em",lh:1.08},
 {id:"instrument",n:"Instrument",h:"Instrument Serif",b:"Inter",w:400,f:1.18,ls:"-.02em",lh:1},
 {id:"space",n:"Space Grotesk",h:"Space Grotesk",b:"Space Grotesk",w:700,f:.96,ls:"-.04em",lh:1.05},
 {id:"brico",n:"Bricolage",h:"Bricolage Grotesque",b:"Bricolage Grotesque",w:800,f:1,ls:"-.03em",lh:1},
 {id:"unbounded",n:"Unbounded",h:"Unbounded",b:"Manrope",w:700,f:.72,ls:"-.03em",lh:1.12,cyr:1},
 {id:"fraunces",n:"Fraunces",h:"Fraunces",b:"Manrope",w:600,f:.98,ls:"-.025em",lh:1.06},
 {id:"caveat",n:"Caveat",h:"Caveat",b:"Manrope",w:700,f:1.3,ls:"0",lh:.95,cyr:1},
 {id:"archivo",n:"Archivo Black",h:"Archivo Black",b:"Inter",w:400,f:.84,ls:"-.03em",lh:1.06},
 {id:"oswald",n:"Oswald",h:"Oswald",b:"Lora",w:600,f:1.1,ls:"-.01em",lh:1.12,u:1,cyr:1},
 {id:"mono",n:"JetBrains Mono",h:"JetBrains Mono",b:"JetBrains Mono",w:700,f:.76,ls:"-.05em",lh:1.16,cyr:1}];
/* c = [background, text, accent, second accent] */
const PALETTES=[
 {id:"ajvar",n:"Ajvar",c:["#F6EBDD","#2B1510","#D1401F","#F0A63A"]},
 {id:"jadran",n:"Jadran",c:["#EAF4F4","#0B2E3C","#0B7A7C","#F4B860"]},
 {id:"novine",n:"Novine",c:["#FFFFFF","#111111","#E0281E","#D4D2CC"]},
 {id:"noc",n:"Noć",c:["#101114","#F5F3EE","#FFD23F","#5B8DEF"]},
 {id:"suma",n:"Šuma",c:["#EEF1E4","#16281C","#2C7545","#E8A33D"]},
 {id:"malina",n:"Malina",c:["#FFF0F3","#3A0A1B","#D61F56","#FFB3C6"]},
 {id:"kajmak",n:"Kajmak",c:["#FFFAF0","#1E1B16","#9A6A17","#A9B78B"]},
 {id:"beton",n:"Beton",c:["#E4E4E1","#1D1F21","#D43A06","#9A9DA1"]},
 {id:"sljiva",n:"Šljiva",c:["#F3ECF3","#2E1437","#7B2D8B","#F2C14E"]},
 {id:"espreso",n:"Espreso",c:["#221813","#F3E6D3","#E08E45","#A5C4B4"]},
 {id:"limun",n:"Limun",c:["#F9E547","#1B1B14","#2F6B3A","#FFFDF0"]},
 {id:"cigla",n:"Cigla",c:["#E9D9C6","#3B2218","#A63D2F","#40798C"]},
 {id:"menta",n:"Menta",c:["#DDF5EA","#10312B","#C93F2B","#43AA8B"]},
 {id:"ponoc",n:"Ponoć",c:["#0E1B3D","#F2EFE6","#FF7A59","#8FB8DE"]}];
/* f, p = the font and palette a style looks best with; grow = how much a short title may grow; tones = background rhythm [first, middle..., last] (0 background, 1 accent, 2 dark) */
const STYLES=[
 {id:"clean",sr:"Čisto",en:"Clean",f:"inter",p:"jadran",grow:1.15,tones:[0,[0],1]},
 {id:"poster",sr:"Plakat",en:"Poster",f:"bebas",p:"ajvar",grow:2.1,tones:[1,[0,2],1]},
 {id:"magazine",sr:"Magazin",en:"Magazine",f:"playfair",p:"novine",grow:1.1,tones:[0,[0],2]},
 {id:"collage",sr:"Kolaž",en:"Collage",f:"caveat",p:"cigla",grow:1.25,tones:[0,[0],0]},
 {id:"grid",sr:"Mreža",en:"Grid",f:"space",p:"beton",grow:1.1,tones:[0,[0],1]},
 {id:"retro",sr:"Retro",en:"Retro",f:"fraunces",p:"ajvar",grow:1.15,tones:[0,[0],0]},
 {id:"film",sr:"Film",en:"Film",f:"instrument",p:"espreso",grow:1,tones:[2,[2],2]},
 {id:"postcard",sr:"Razglednica",en:"Postcard",f:"dmserif",p:"malina",grow:1.1,tones:[0,[0],0]},
 {id:"bignum",sr:"Veliki broj",en:"Big number",f:"archivo",p:"ponoc",grow:1.15,tones:[0,[0],1]}];
const LAYOUTS=[["cover","Naslovna","Cover"],["text","Tekst","Text"],["list","Lista","List"],["number","Broj","Number"],["quote","Citat","Quote"],["compare","Poređenje","Compare"],["end","Kraj","End"]];
const TSIZE={cover:150,text:122,list:104,number:600,quote:128,compare:104,end:126};
const FIELDS=["kicker","title","body"];
const byId=(a,id)=>a.find(x=>x.id===id);
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const rich=s=>esc(s).replace(/\\\*/g,"\u0001").replace(/\*([^*\n]+)\*/g,"<em>$1</em>").replace(/\u0001/g,"*").replace(/\n/g,"<br>");      // *word* = accent colour, \* = a star somebody typed
const hexOk=h=>/^#[0-9a-f]{6}$/i.test(h);
const lum=h=>{const v=[1,3,5].map(i=>parseInt(h.substr(i,2),16)/255).map(x=>x<=.03928?x/12.92:((x+.055)/1.055)**2.4);return .2126*v[0]+.7152*v[1]+.0722*v[2]};
const contrast=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
const mix=(a,b,t)=>"#"+[1,3,5].map(i=>Math.round(parseInt(a.substr(i,2),16)*(1-t)+parseInt(b.substr(i,2),16)*t).toString(16).padStart(2,"0")).join("");
const best=(on,...c)=>{const min=typeof c[0]==="number"?c.shift():4.5,m=c.reduce((a,b)=>contrast(on,b)>contrast(on,a)?b:a);return contrast(on,m)>=min?m:(contrast(on,"#ffffff")>contrast(on,"#111111")?"#ffffff":"#111111")};

function paletteOf(S){
  const p=S.palette;
  if(p==="brand"&&S.brand?.palette?.every(hexOk))return S.brand.palette;
  if(Array.isArray(p)&&p.length===4&&p.every(hexOk))return p;
  return (byId(PALETTES,p)||PALETTES[0]).c;
}
function fontOf(S){
  if(S.font==="brand"&&S.brand?.fonts){const h=S.brand.fonts.head,b=S.brand.fonts.body,k=FONTS.find(f=>f.h===h);
    const own=(S.brand.files||[]).filter(x=>x.name===h&&!x.it),ws=own.map(x=>x.w||400);
    return {...(k||{w:700,f:.95,ls:"-.02em",lh:1.08}),...(own.length&&!own.some(x=>x.vf)?{w:ws.includes(700)?700:Math.max(...ws)}:{}),...(S.brand.fonts.weight?{w:S.brand.fonts.weight}:{}),...(S.brand.fonts.caps!==undefined?{u:S.brand.fonts.caps?1:0}:{}),id:"brand",n:h,h,b:b||h}}
  if(S.font&&typeof S.font==="object")return {w:700,f:.95,ls:"-.02em",lh:1.08,id:"own",n:S.font.h,...S.font};
  return byId(FONTS,S.font)||FONTS[0];
}
function toneOf(S,i){
  const t=S.slides[i].tone;if(t===0||t===1||t===2)return t;
  const st=byId(STYLES,S.style)||STYLES[0],n=S.slides.length;
  if(i===0)return st.tones[0];if(i===n-1&&n>2)return st.tones[2];
  return st.tones[1][(i-1)%st.tones[1].length];
}
/* brand.look = what the brand book measures: dots, accent per ground, sizes and places. Used while the post wears the brand's own style */
const brandLook=S=>S.palette==="brand"&&S.brand?.look||null;
const byGround=(o,h)=>o&&typeof o==="object"?Object.entries(o).find(([k])=>k.toLowerCase()===h.toLowerCase())?.[1]:undefined;
function lookOf(S,i,mode){
  const l=brandLook(S),s=S.slides[i],pic=mode==="cut";if(!l||S.style!==S.brand.style||!["none","cut","full","top"].includes(mode))return null;
  const o={top:64,foot:1243,title:225,body:54,kicker:36,small:36,gap:30,lh:1.02,...l,...(l[s.layout]||{}),...(s.box||{})};
  if(pic){Object.assign(o,{at:[0,675,1080,675],title:Math.min(o.title,158)},l.pic||{},s.box?.pic||{});
    if(o.foot>o.at[1]){o.till=o.at[1];o.at=[o.at[0],o.at[1],o.at[2],Math.min(o.at[3],o.foot-20-o.at[1])]}}      // the handle stays at the bottom, the picture ends above it
  else if(mode==="full")Object.assign(o,{valign:"bottom",top:400,title:Math.min(o.title,130)},l.photo||{},s.box?.photo||{});
  else if(mode==="top")Object.assign(o,{valign:"top",top:671,title:Math.min(o.title,120)},l.photo||{},s.box?.photo||{}),o.at&&(l.photo?.top??s.box?.photo?.top)==null&&(o.top=o.at[1]+o.at[3]+44);
  if(mode==="none"||mode==="cut")o.logo_top??=l.logo_top;else o.logo_top=l.photo?.logo_top??s.box?.photo?.logo_top;      // on a photo the logo goes over the picture only when the book says so
  // the book measures a 1080 x 1350 post; other formats keep the same order in their own safe height
  const H=(FORMATS[S.format]||FORMATS["4:5"])[1],T=H===1920?250:64,B=H===1920?1500:H-64,y=v=>Math.round(T+(v-64)*(B-T)/1222);
  if(H!==1350){if(o.at){const [a,b,w,h]=o.at,t=b<=0?(H===1920&&pic?T:0):y(b),e=b+h>=1350&&H!==1920?H:y(b+h);o.at=[a,t,w,e-t]}if(o.till)o.till=y(o.till);if(o.logo_top!=null)o.logo_top=y(o.logo_top);o.top=y(o.top);o.foot=y(o.foot)}if(mode==="top"&&!o.at)o.top=Math.max(o.top,Math.round(H*.46)+44);
  return o;
}
function colorsOf(S,i,own){                                // own = the flat ground of a cut-out picture that has no see-through one
  const [bg,ink,acc,acc2]=paletteOf(S),t=toneOf(S,i),im=S.slides[i].img,G=hexOk(S.slides[i].ground||"")?S.slides[i].ground:own&&S.palette==="brand"&&(S.brand?.colors||[]).filter(hexOk).find(c=>[1,3,5].every(k=>Math.abs(parseInt(c.substr(k,2),16)-parseInt(own.substr(k,2),16))<7))||own;
  const lk=brandLook(S),own3=S.palette==="brand"?3:4.5;      // a brand's own text colour stays as long as big letters can be read (3:1)
  let c;
  if(G){const k=best(G,own3,ink,bg);c={bg:G,ink:k,acc:[acc,acc2,bg,"#ffffff"].find(x=>contrast(G,x)>=3&&x.toLowerCase()!==k.toLowerCase())||k,acc2:contrast(G,acc2)>1.5?acc2:acc}}
  else if(t===1)c={bg:acc,ink:best(acc,own3,bg,ink),acc:contrast(acc,acc2)>1.7?acc2:best(acc,ink,bg),acc2:bg};
  else if(t===2){const d=lum(bg)<lum(ink)?bg:ink,l=d===bg?ink:bg;c={bg:d,ink:best(d,l),acc:contrast(d,acc)>2.2?acc:acc2,acc2}}
  else c={bg,ink:best(bg,own3,ink),acc,acc2};
  if(modeOf(im)==="full"&&S.style!=="collage"&&S.style!=="postcard"){c={bg:"#0d0d0d",ink:"#ffffff",acc:contrast("#0d0d0d",acc)>4.5?acc:contrast("#0d0d0d",acc2)>4.5?acc2:"#ffffff",acc2}}
  const A=byGround(lk?.accent,c.bg),I=byGround(lk?.ink,c.bg);if(hexOk(A||""))c.acc=A;if(hexOk(I||""))c.ink=I;
  c.onacc=best(c.acc,c.bg,c.ink);c.onacc2=best(c.acc2,c.ink,c.bg);
  c.acct=contrast(c.bg,c.acc)>=(hexOk(A||"")?1.6:3)?c.acc:c.ink;            // accent used as text colour
  c.sub=mix(c.ink,c.bg,.22);if(contrast(c.sub,c.bg)<4.5)c.sub=c.ink;
  c.line=mix(c.bg,c.ink,.2);c.soft=mix(c.bg,c.ink,.09);
  return c;
}
/* The person's own font files, each with its real weight */
const brandFaces=(S,file)=>(S.brand?.files||[]).map(f=>new FontFace(f.name,`url("${file(f.file)}")`,{weight:f.vf?"100 900":String(f.w||400),style:f.it?"italic":"normal"}));
/* load, not decode(): decode() can wait for seconds in a page that is not being painted */
const loadPic=u=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=no;i.src=u});
/* Looks at the logo once: its average colour, its shape, and whether it stands on its own box */
const LOGOS={};
async function prepLogo(S,file){
  const n=S.brand?.logo;if(!n||LOGOS[n])return;
  try{const i=await loadPic(file(n));const c=document.createElement("canvas"),W=c.width=120,H=c.height=60,g=c.getContext("2d");g.drawImage(i,0,0,W,H);
    const d=g.getImageData(0,0,W,H).data,s=[0,0,0,0];for(let k=0;k<d.length;k+=4)if(d[k+3]>128){s[0]+=d[k];s[1]+=d[k+1];s[2]+=d[k+2];s[3]++}
    const seen={};for(let k=0;k<d.length;k+=4)if(d[k+3]>200){const h=[d[k],d[k+1],d[k+2]].map(x=>Math.min(255,Math.round(x/32)*32).toString(16).padStart(2,"0")).join("");seen[h]=(seen[h]||0)+1}
    const main=Object.entries(seen).filter(([,n])=>n>s[3]*.004).map(([h])=>"#"+h);
    const box=[0,W-1,(H-1)*W,H*W-1].every(p=>d[p*4+3]>230);
    if(s[3])LOGOS[n]={c:"#"+s.slice(0,3).map(x=>Math.round(x/s[3]).toString(16).padStart(2,"0")).join(""),r:(i.naturalWidth||2)/(i.naturalHeight||1),box,main}}catch{}
}
/* Looks at a cut-out picture once: a drawing on one flat colour (a JPG) gives the slide its ground, and its empty margins are cut off */
const PICS={};
async function prepPics(S,file){
  await Promise.all(S.slides.filter(s=>s.img?.src&&s.img.mode==="cut").map(async s=>{const u=file(s.img.src);if(PICS[u]!==undefined)return;PICS[u]=await flatPic(u)}));
}
async function flatPic(u){
  try{const i=await loadPic(u);const W=120,H=Math.max(20,Math.round(120*i.naturalHeight/i.naturalWidth)),c=document.createElement("canvas");c.width=W;c.height=H;const g=c.getContext("2d");g.drawImage(i,0,0,W,H);
    const d=g.getImageData(0,0,W,H).data,edge=()=>{let l=W,r=0,t=H,b=0;for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(d[(y*W+x)*4+3]>40){l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y)}if(!(r>l&&b>t))return null;const cs={};let n=0;for(let k=0;k<d.length;k+=4)if(d[k+3]>200){n++;const h="#"+[0,1,2].map(j=>Math.min(255,Math.round(d[k+j]/12)*12).toString(16).padStart(2,"0")).join("");cs[h]=(cs[h]||0)+1}return{b:[l/W,t/H,(r+1)/W,(b+1)/H],r:W/H,cs,n}},at=(x,y)=>[...d.slice((y*W+x)*4,(y*W+x)*4+4)],q=[at(1,1),at(W-2,1),at(1,H-2),at(W-2,H-2)];if(q.every(p=>p[3]<10))return edge();if(q.some(p=>p[3]<250))return null;
    const m=[0,1,2].map(k=>Math.round(q.reduce((a,p)=>a+p[k],0)/4)),off=p=>Math.max(...m.map((v,k)=>Math.abs(v-p[k])));
    if(q.some(p=>off(p)>5))return null;for(let x=1;x<W-1;x++)if(off(at(x,1))>7)return null;
    let l=W,r=0,t=H,b=0;for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(off(at(x,y))>26){l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y)}
    if(r<=l||b<=t)return null;return{c:"#"+m.map(v=>v.toString(16).padStart(2,"0")).join(""),b:[l/W,t/H,(r+1)/W,(b+1)/H],r:W/H,src:await cutFlat(i,m)}}catch{return null}
}
/* The flat colour around the drawing becomes see-through, from the edges inwards, so the same colour inside the drawing stays */
async function cutFlat(i,m){
  const W=i.naturalWidth,H=i.naturalHeight,c=document.createElement("canvas");c.width=W;c.height=H;const g=c.getContext("2d");g.drawImage(i,0,0);
  const D=g.getImageData(0,0,W,H),d=D.data,st=new Int32Array(W*H),seen=new Uint8Array(W*H),tol=Math.min(...m)>245?5:12;let n=0;
  const go=p=>{if(!seen[p]){const k=p*4;if(Math.abs(d[k]-m[0])<=tol&&Math.abs(d[k+1]-m[1])<=tol&&Math.abs(d[k+2]-m[2])<=tol){seen[p]=1;st[n++]=p}}};
  for(let x=0;x<W;x++){go(x);go((H-1)*W+x)}for(let y=0;y<H;y++){go(y*W);go(y*W+W-1)}
  while(n){const p=st[--n],x=p%W;d[p*4+3]=0;if(x)go(p-1);if(x<W-1)go(p+1);if(p>=W)go(p-W);if(p<W*(H-1))go(p+W)}
  g.putImageData(D,0,0);return new Promise(r=>c.toBlob(b=>r(b?URL.createObjectURL(b):null),"image/png"));
}
const modeOf=im=>!im?.src?"none":["full","top","card","cut"].includes(im.mode)?im.mode:"full";
const near=(a,b)=>[1,3,5].every(k=>Math.abs(parseInt(a.substr(k,2),16)-parseInt(b.substr(k,2),16))<26);
/* How much of a see-through drawing has the colour of the ground: from .45 on it can hardly be seen */
const melt=(u,bg)=>{const p=PICS[u];return p?.cs?Object.entries(p.cs).reduce((a,[h,n])=>a+(near(h,bg)?n:0),0)/(p.n||1):0};
/* Logo in the footer. Where its own colours would disappear, it is drawn in one readable colour */
function logoHTML(S,i,C,file,onpic){
  const n=S.brand?.logo;if(!n||S.logo===false||(S.logo==="end"&&i<S.slides.length-1))return"";
  const m=LOGOS[n],g=S.style==="collage"?C.acc2:S.style==="film"?"#000000":C.bg,home=g.toLowerCase()===paletteOf(S)[0].toLowerCase();
  const w=+S.brand.logo_w||0,big=w&&m?`width:${w}px;height:${Math.round(w/m.r)}px;max-width:none;`:"";          // logo_w = the width the brand book asks for
  if(m&&!m.box&&(onpic||contrast(m.c,g)<(home?1.6:3)||m.main.length>1&&m.main.some(c=>near(c,g))))return `<i class="logo mono" style="${big||`width:${Math.min(230,Math.round(52*m.r))}px;`}--logo:url(&quot;${esc(file(n))}&quot;)"></i>`;
  return `<img class="logo" style="${big}" src="${esc(file(n))}" alt="">`;
}
/* One slide as HTML. o.edit = text can be edited, o.file = turns a file name into an address */
function slideHTML(S,i,o={}){
  const s=S.slides[i],st=byId(STYLES,S.style)||STYLES[0],F=fontOf(S),flat=S.slides[i].img?.mode==="cut"&&PICS[(o.file||(x=>x))(S.slides[i].img.src)]||null,C=colorsOf(S,i,flat?.c),[W,H]=FORMATS[S.format]||FORMATS["4:5"];
  const L=TSIZE[s.layout]?s.layout:"text",n=S.slides.length,file=o.file||(x=>x),ed=o.edit?' contenteditable="true" spellcheck="false"':"";
  const z=s.size||{},pos=s.pos||{},al=s.align||{},col=s.color||{};
  const fs=k=>{let r="";if(z[k])r+=`--u:${+z[k]};`;if(pos[k])r+=`left:${+pos[k][0]}px;top:${+pos[k][1]}px;`;
    if(["left","center","right"].includes(al[k]))r+=`text-align:${al[k]};`;if(["ink","acc"].includes(col[k]))r+=`color:var(--${col[k]==="acc"?"acct":"ink"});`;return r};
  const f=(k,tag,cls)=>{let v=s[k];if(k==="title"&&L==="number"&&v&&String(v).length<16)v=String(v).trim().replace(/ /g,"\u00a0");if(!v&&!o.edit)return"";if(!v&&k!=="title"&&!(o.show||[]).includes(k))return"";
    return `<${tag} class="${cls} fld" data-f="${k}" style="${fs(k)}"${ed}>${rich(v)}</${tag}>`};
  let list="";
  if(L==="list"||L==="compare"){
    const it=(s.items||[]).filter(x=>o.edit||String(x).replace(/\|/g,"").trim());
    list=`<div class="${L==="list"?"l":"cmp"}">`+it.map((x,k)=>{
      if(L==="compare"){const p=String(x).split("|"),a=p.length>1?p[0].trim():"",b=p.length>1?p.slice(1).join("|").trim():x;
        return `<div class="ci"><b class="fld" data-f="i${k}a" style="${fs("i"+k+"a")}"${ed}>${rich(a)}</b><span class="fld" data-f="i${k}b" style="${fs("i"+k+"b")}"${ed}>${rich(b)}</span></div>`}
      return `<div class="li"><i>${k+1}</i><span class="fld" data-f="i${k}" style="${fs("i"+k)}"${ed}>${rich(x)}</span></div>`}).join("")+"</div>";
  }
  const im=s.img?.src?s.img:null,cut=modeOf(im)==="cut",mode=cut?"card":modeOf(im);   // cut = a cut-out drawing: whole, no frame, under the text
  const K=lookOf(S,i,cut?"cut":im?mode:"none"),px=K?.at?`left:${K.at[0]}px;top:${K.at[1]}px;width:${K.at[2]}px;height:${K.at[3]}px`:"";
  const pic=im?`<div class="pic${flat?.c?" flat":""}"${px?` style="${px}"`:""}><div class="fitp"${flat?` data-b="${flat.b.join()}" data-r="${flat.r}"${K?.sit?' data-sit="1"':""}`:""}><img src="${esc(flat?.src||file(im.src))}" alt="" draggable="false" style="object-position:${+(im.x??50)}% ${+(im.y??50)}%;transform:scale(${+(im.z||1)});transform-origin:${+(im.x??50)}% ${+(im.y??50)}%"></div></div>`:"";
  const extra=(s.extra||[]).map((x,k)=>`<div class="x fld${x.h?" xh":""}" data-f="x${k}" style="left:${+x.x||0}px;top:${+x.y||0}px;--u:${+x.s||1};color:var(--${x.c==="acc"?"acct":"ink"});text-align:${["center","right"].includes(x.a)?x.a:"left"}"${ed}>${rich(x.t)}</div>`).join("");
  const logo=logoHTML(S,i,C,file,K?.logo_top!=null&&(mode==="full"||mode==="top"));
  const num=S.nums!==false&&n>1?`<span class="num">${i+1}<u>/</u>${n}</span>`:"";
  const lgh=logo&&S.brand?.logo_w&&LOGOS[S.brand.logo]?Math.round(S.brand.logo_w/LOGOS[S.brand.logo].r):logo?52:0,up=logo&&(K?.logo==="top"||K?.logo_top!=null),own=K?.logo_top!=null;
  let kv="",dots="";
  if(K){const ft=K.foot+43-(up?43:Math.max(43,lgh)),top=K.top+(up&&!own?lgh+K.gap:0),till=K.till?Math.min(K.till,ft):ft;
    kv=`--ts:${K.title}px;--lh:${K.lh};--kt:${top}px;--kh:${till-K.gap-top}px;--kb:${K.body}px;--kk:${K.kicker}px;--ks:${K.small}px;--kg:${K.gap}px;--kf:${ft}px;--kfh:${K.foot+43-ft}px;--kl:${own?K.logo_top:K.top}px;${K.body_weight?`--kbw:${+K.body_weight};`:""}${K.body_lh?`--kbl:${+K.body_lh};`:""}${K.radius!=null?`--kr:${+K.radius}px;`:""}${K.small_weight?`--ksw:${+K.small_weight};`:""}${K.margin?`--px:${K.margin}px;`:""}--ka:${K.valign==="bottom"?"flex-end":"flex-start"};${K.ls?`--ls:${K.ls};`:""}`;
    if(K.dots){const d=byGround(K.dots,C.bg)||mix(C.bg,lum(C.bg)<.2?"#ffffff":"#000000",.08),[r,q]=K.dot||[3,18];dots=`background-image:radial-gradient(circle,${d} ${r}px,transparent ${r+.9}px),radial-gradient(circle,${d} ${r}px,transparent ${r+.9}px);background-size:${q}px ${q}px;background-position:0 0,${q/2}px ${q/2}px;`}}
  const v=`--W:${W}px;--H:${H}px;--bg:${C.bg};--ink:${C.ink};--acc:${C.acc};--acc2:${C.acc2};--onacc:${C.onacc};--onacc2:${C.onacc2};--acct:${C.acct};--sub:${C.sub};--line:${C.line};--soft:${C.soft};`+
    `--fh:'${F.h.replace(/['\\;]/g,"")}';--fb:'${(F.b||F.h).replace(/['\\;]/g,"")}';--hw:${+F.w};--ls:${F.ls};--lh:${+F.lh};--ts:${TSIZE[L]*F.f}px;--tt:${F.u?"uppercase":"none"}${S.brand?.logo_w&&LOGOS[S.brand.logo]?`;--lgh:${Math.round(S.brand.logo_w/LOGOS[S.brand.logo].r)}px`:""};${kv}${dots}`;
  return `<div class="s st-${st.id} ly-${L} im-${mode}${cut?" cut":""}${K?` look${K.deco?"":" plain"}${K.number==="ink"?" nink":""}${K.kicker_color==="ink"?" kink":""}${K.radius!=null?" rad":""}${up&&own&&(mode==="full"||mode==="top")?" onpic":""}${logo&&!up?" lfoot":""}`:""}${logo&&S.brand?.logo_w&&LOGOS[S.brand.logo]?" biglogo":""} fm-${(FORMATS[S.format]?S.format:"4:5").replace(":","x")} v${i%3}${(s.body||"").length>110?" long":""}${C.acct===C.ink?" noacc":""}" data-grow="${K||L==="number"?1:mode==="full"||mode==="top"?Math.min(1.1,st.grow):st.grow}" style="${v}">
<div class="deco"><i class="d1"></i><i class="d2"></i><i class="d3"></i><b class="ghost">${i+1}</b></div>${mode==="card"&&!K?"":pic}<div class="scrim"></div>
<div class="in">${f("kicker","div","k")}${f("title","h1","t")}${list}${f("body","p","b")}${mode==="card"&&!K?pic:""}</div>${extra}${up?`<div class="ltop">${logo}</div>`:""}
<div class="ft">${up?"":logo}<span class="hd">${esc(S.handle||"")}</span>${num}${i<n-1&&n>1&&S.arrow!==false&&!(S.style===S.brand?.style&&brandLook(S)?.arrow===false)?'<svg class="ar" viewBox="0 0 60 30"><path d="M2 15H56M44 3L56 15L44 27" fill="none" stroke="currentColor" stroke-width="4"/></svg>':""}</div></div>`;
}
/* Shrink the text until it fits its frame (short titles start bigger). Returns the final scale. */
function fitSlide(el){
  const moved=[...el.querySelectorAll(".in .fld")].filter(x=>x.style.left||x.style.top).map(x=>[x,x.style.left,x.style.top]);moved.forEach(([x])=>x.style.left=x.style.top="");      // where the person moved a text says nothing about whether it fits
  const box=el.querySelector(".in"),t=el.querySelector(".t");let z=+el.dataset.grow||1;
  // Measured from where the parts really stand: text pushed up out of the box does not count as scroll height
  const cs=getComputedStyle(box),kids=[...box.children].filter(x=>getComputedStyle(x).position!=="absolute"&&(x.offsetHeight||x.offsetWidth));
  const T=parseFloat(cs.paddingTop),B=()=>box.clientHeight-parseFloat(cs.paddingBottom),L=parseFloat(cs.paddingLeft),R=()=>box.clientWidth-parseFloat(cs.paddingRight);
  // the tails of g, j, p hang a little below the last line: that is not overflow
  const tail=()=>.3*Math.max(0,...[...box.querySelectorAll(".fld")].map(x=>parseFloat(getComputedStyle(x).fontSize)));
  const boxed=el.classList.contains("st-collage")||el.classList.contains("st-postcard"),photo=el.classList.contains("im-full")&&!boxed;
  const over=()=>{if(photo&&z>.55&&kids.length&&(kids.at(-1).offsetTop+kids.at(-1).offsetHeight-kids[0].offsetTop)>el.offsetHeight*.42)return true;if(box.scrollHeight>box.clientHeight+1+tail())return true;
    for(const x of kids)if(x.offsetTop<T-2||x.offsetTop+x.offsetHeight>B()+2||x.offsetLeft<L-2||x.offsetLeft+x.offsetWidth>R()+2)return true;
    for(const x of box.querySelectorAll(".fld,.ci"))if(x.scrollWidth>x.clientWidth+2)return true;return false};
  el.style.setProperty("--z",z);el.style.setProperty("--zb",1);
  const cmp=el.querySelector(".cmp");if(cmp){cmp.classList.remove("stk");if([...cmp.querySelectorAll(".fld")].some(x=>x.scrollWidth>x.clientWidth+2))cmp.classList.add("stk")}      // a long word: the boxes go one under the other
  const low=el.classList.contains("ly-number")?.16:.3;while(over()&&z>low){z*=.95;el.style.setProperty("--z",z.toFixed(3));el.style.setProperty("--zb",Math.max(.62,Math.min(1,z*(el.classList.contains("look")?1.7:1.12))).toFixed(3))}
  const bad=over();      // before the picture is scaled: its empty margins are not text
  const fp=el.querySelector(".fitp[data-b]");
  if(fp){const [l,u,r,b]=fp.dataset.b.split(",").map(Number),W=fp.offsetWidth,H=fp.offsetHeight,q=+fp.dataset.r,w=Math.min(W,H*q),h=w/q,k=Math.min(4,(el.classList.contains("look")?.96:.98)*Math.min(W/((r-l)*w),H/((b-u)*h)));
    fp.style.transform=`scale(${k}) translate(${-((l+r)/2-.5)*w}px,${fp.dataset.sit?H/2/k-(b-.5)*h:-((u+b)/2-.5)*h}px)`}
  const first=kids.find(x=>!x.classList.contains("pic"));if(first)el.style.setProperty("--st",el.offsetHeight-box.offsetTop-first.offsetTop+"px");  // how high the dark ground behind text on a photo must reach
  el.dataset.z=z.toFixed(2);el.dataset.over=bad?1:0;moved.forEach(([x,l,t])=>{x.style.left=l;x.style.top=t});return z;
}
/* A letter the font does not have is drawn in another font: the same letter then changes its width with the fallback */
const GLYPH={};
function noGlyph(font,w,ch){
  // check() also says yes to a font that is not on the page yet, so look for a loaded one first
  if(![...document.fonts].some(f=>f.status==="loaded"&&f.family.replace(/["']/g,"")===font)||!document.fonts.check(`${w} 20px '${font}'`,ch))return false;
  return GLYPH[font+w+ch]??=(()=>{const m=f=>{const e=document.createElement("span");e.textContent=ch.repeat(5);e.style.cssText=`position:absolute;left:-9999px;top:0;visibility:hidden;white-space:nowrap;letter-spacing:0;font:${w} 100px '${font.replace(/['\\;]/g,"")}',${f}`;document.body.append(e);const x=e.getBoundingClientRect().width;e.remove();return x};return Math.abs(m("monospace")-m("serif"))>1})()}
/* What could go wrong on Instagram, in plain words */
function slideIssues(S,i,el){
  const s=S.slides[i],r=[],[W,H]=FORMATS[S.format]||FORMATS["4:5"];
  if(el.dataset.over==="1")r.push("overflow");
  const words=[s.title,s.body,...(s.items||[])].join(" ").split(/\s+/).filter(Boolean).length;
  if([...el.querySelectorAll(".pic img")].some(x=>x.complete&&!x.naturalWidth))r.push("picture");
  if(!words&&!s.img?.src&&!(s.extra||[]).length)r.push("empty");
  const all=[s.kicker,s.title,s.body,...(s.items||[]),...(s.extra||[]).map(x=>x.t)].map(x=>String(x??"").replace(/\\\*/g,""));
  if(all.some(t=>t.replace(/\*([^*\n]+)\*/g,"").includes("*")||/\*\*/.test(t)))r.push("stars");
  if(s.items?.length&&!/list|compare/.test(s.layout||""))r.push("items");
  {const C=colorsOf(S,i,s.ground?null:undefined);if(!el.classList.contains("im-full")&&!el.classList.contains("cut")&&contrast(C.bg,C.ink)<2.6)r.push("contrast")}
  if(el.classList.contains("cut")&&melt(el.querySelector(".pic img")?.getAttribute("src"),colorsOf(S,i).bg)>=.45)r.push("melts");
  if(words>45)r.push("words");
  if(i===0&&(s.title||"").split(/\s+/).length>12)r.push("hook");
  const k=el.getBoundingClientRect().width/W||1,R=el.getBoundingClientRect();
  for(const x of el.querySelectorAll(".fld")){if(!x.textContent.trim())continue;
    if(parseFloat(getComputedStyle(x).fontSize)<27)r.push("small");
    const q=getComputedStyle(x),fam=q.fontFamily.split(",")[0].replace(/["']/g,"").trim(),up=q.textTransform==="uppercase"?x.textContent.toUpperCase():x.textContent;
    if([...new Set(up)].some(c=>/\p{L}/u.test(c)&&noGlyph(fam,q.fontWeight,c)))r.push("glyph");
    const b=x.getBoundingClientRect(),g=document.createRange();g.selectNodeContents(x);const c0=g.getBoundingClientRect(),c={left:c0.left,right:c0.right,top:Math.max(c0.top,b.top),bottom:Math.min(c0.bottom,b.bottom)};     // a font's empty space above and below its letters is not text
    if((c.left-R.left)/k<30||(R.right-c.right)/k<30||(c.top-R.top)/k<30||(R.bottom-c.bottom)/k<30)r.push("edge")}
  const hd=el.querySelector(".ft .hd");if(hd&&hd.scrollWidth>hd.clientWidth+2)r.push("handle");
  const tx=[...el.querySelectorAll(".fld")].filter(x=>x.textContent.trim()).map(x=>{const g=document.createRange();g.selectNodeContents(x);return[x,g.getBoundingClientRect()]}),free=x=>x.classList.contains("x")||s.pos?.[x.dataset.f];
  tx.forEach(([a,p],m)=>tx.slice(m+1).forEach(([b,q])=>{if((free(a)||free(b))&&Math.min(p.right,q.right)-Math.max(p.left,q.left)>14*k&&Math.min(p.bottom,q.bottom)-Math.max(p.top,q.top)>22*k)r.push("overlap")}));
  const ft=[...el.querySelectorAll(".ft>*,.ltop>*")].map(x=>x.getBoundingClientRect());
  if(tx.some(([a,p])=>free(a)&&ft.some(q=>q.width&&Math.min(p.right,q.right)-Math.max(p.left,q.left)>10*k&&Math.min(p.bottom,q.bottom)-Math.max(p.top,q.top)>8*k)))r.push("overlap");
  return [...new Set(r)];
}
/* Not wrong, but dull or weak: only for --check */
function slideNotes(S,i,el){
  const r=[],s=S.slides[i],R=el.getBoundingClientRect(),b=[...el.querySelectorAll(".in .fld,.ci,.x")].filter(x=>x.textContent.trim()).map(x=>x.getBoundingClientRect().bottom);
  if(!s.img?.src&&b.length&&(Math.max(...b)-R.top)/R.height<.56)r.push("half");
  if(/im-(full|top)/.test(el.className)&&[...el.querySelectorAll(".pic img")].some(x=>x.naturalWidth&&x.naturalWidth<700&&!/\.svg/i.test(x.src)))r.push("tiny");
  const im=el.classList.contains("im-full")&&el.querySelector(".pic img");
  if(im&&im.naturalWidth)try{const c=document.createElement("canvas");c.width=c.height=24;const g=c.getContext("2d");g.drawImage(im,0,0,24,24);const d=g.getImageData(0,12,24,12).data;let v=0;for(let k=0;k<d.length;k+=4)v+=.3*d[k]+.59*d[k+1]+.11*d[k+2];if(v/(d.length/4)>165)r.push("light")}catch{}
  return r;
}
if(typeof module!=="undefined")module.exports={FONTS,PALETTES,STYLES,LAYOUTS,contrast};
