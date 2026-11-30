/* FTS Brasil — busca de produtos no topo (lupa). Dados: window.FTS_BUSCA_D = {s:[[segmento, caminho, pagina]], d:[[titulo, categoria, indiceSegmento, dataIndex]]}.
   Raiz do site: window.FTS_BUSCA_ROOT, ou a pasta acima de /busca/ (funciona em qualquer endereço base e abrindo o arquivo direto). */
(function(){
if(window.__ftsHs)return;window.__ftsHs=1;
var ROOT=window.FTS_BUSCA_ROOT;
if(!ROOT){var cs=document.currentScript;try{ROOT=new URL("../",cs.src).href}catch(e){ROOT="/"}}
var B=window.FTS_BUSCA_D;if(!B||!B.d||!B.d.length)return;
var S=B.s,D=B.d;
function norm(s){return String(s||"").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"")}
var N=D.map(function(r){return{t:norm(r[0]),h:norm(r[0]+" "+r[1]+" "+S[r[2]][0]+" "+S[r[2]][2])}});
var ICON='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>';
var XICON='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg>';
var ov,inp,list,stat,lastBtn,sel=-1,items=[];
function url(i){return new URL(S[i][1],ROOT).href}
function clean(p){return p.replace(/index\.html$/,"").replace(/\/+$/,"")}
function same(u){return clean(new URL(u).pathname)===clean(location.pathname)}
function goTo(i){
  var tries=0;
  function run(){
    var card=document.querySelector('.fts-card[data-index="'+i+'"]');
    if(!card){if(tries++<80)setTimeout(run,250);return}
    if(card.hidden){var rb=document.querySelector(".fts-reset");if(rb)rb.click()}
    setTimeout(function(){
      card.scrollIntoView({behavior:"smooth",block:"center"});
      card.classList.add("fts-hs-flash");
      setTimeout(function(){card.classList.remove("fts-hs-flash")},3400);
    },150);
  }
  if(document.readyState==="complete")run();else window.addEventListener("load",run);
}
function fromHash(){var m=location.hash.match(/fts-produto-(\d+)/);if(m)goTo(parseInt(m[1],10))}
function hl(el,text,toks){
  var n=norm(text),ranges=[];
  if(n.length===text.length){toks.forEach(function(t){var p=n.indexOf(t);if(p>-1)ranges.push([p,p+t.length])})}
  if(!ranges.length){el.textContent=text;return}
  ranges.sort(function(a,b){return a[0]-b[0]});
  var m=[],c=ranges[0];
  for(var k=1;k<ranges.length;k++){var r=ranges[k];if(r[0]<=c[1]){c[1]=Math.max(c[1],r[1])}else{m.push(c);c=r}}
  m.push(c);
  var pos=0;
  m.forEach(function(r){
    if(r[0]>pos)el.appendChild(document.createTextNode(text.slice(pos,r[0])));
    var mk=document.createElement("mark");mk.textContent=text.slice(r[0],r[1]);el.appendChild(mk);pos=r[1];
  });
  if(pos<text.length)el.appendChild(document.createTextNode(text.slice(pos)));
}
function setSel(n){
  if(!items.length)return;
  if(sel>-1&&items[sel])items[sel].classList.remove("is-sel");
  sel=(n+items.length)%items.length;
  items[sel].classList.add("is-sel");
  items[sel].scrollIntoView({block:"nearest"});
}
function render(q){
  var toks=norm(q).split(/\s+/).filter(Boolean).map(function(t){return t.length>3&&t.charAt(t.length-1)==="s"?t.slice(0,-1):t});
  list.textContent="";sel=-1;items=[];
  if(!toks.length){stat.textContent="Digite o nome do produto, a série ou a categoria.";return}
  var res=[];
  D.forEach(function(r,i){
    var n=N[i],sc=0;
    for(var k=0;k<toks.length;k++){
      var t=toks[k],p=n.t.indexOf(t);
      if(p>-1){sc+=(p===0||n.t.charAt(p-1)===" ")?0:1}
      else if(n.h.indexOf(t)>-1){sc+=2}
      else return;
    }
    res.push([sc,i]);
  });
  res.sort(function(a,b){return a[0]-b[0]||a[1]-b[1]});
  var total=res.length,shown=res.slice(0,40);
  if(!total){stat.textContent="Nenhum produto encontrado para “"+q.trim()+"”.";return}
  stat.textContent=total===1?"1 produto encontrado":(total>40?total+" produtos encontrados — mostrando os 40 mais relevantes":total+" produtos encontrados");
  shown.forEach(function(x){
    var r=D[x[1]],sg=S[r[2]],li=document.createElement("li"),a=document.createElement("a");
    a.className="fts-hs-item";a.href=url(r[2])+"#fts-produto-"+r[3];a.setAttribute("data-s",r[2]);a.setAttribute("data-i",r[3]);
    var nm=document.createElement("span");nm.className="fts-hs-name";hl(nm,r[0],toks);
    var mt=document.createElement("span");mt.className="fts-hs-meta";
    if(norm(r[1])!==norm(sg[2])){var b=document.createElement("b");b.textContent=r[1];mt.appendChild(b);mt.appendChild(document.createTextNode(" · "))}
    mt.appendChild(document.createTextNode(sg[0]));
    a.appendChild(nm);a.appendChild(mt);li.appendChild(a);list.appendChild(li);items.push(a);
  });
}
function close(){
  if(!ov||!ov.classList.contains("is-open"))return;
  ov.classList.remove("is-open");document.documentElement.classList.remove("fts-hs-lock");
  if(lastBtn){lastBtn.setAttribute("aria-expanded","false");try{lastBtn.focus({preventScroll:true})}catch(e){}}
}
function build(){
  if(ov)return;
  ov=document.createElement("div");ov.className="fts-hs-ov";ov.setAttribute("role","dialog");ov.setAttribute("aria-modal","true");ov.setAttribute("aria-label","Buscar produtos");
  ov.innerHTML='<div class="fts-hs-panel"><form class="fts-hs-form" role="search" action="#" onsubmit="return false">'+ICON+'<input class="fts-hs-input" type="search" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search" placeholder="Digite o produto, a série ou a categoria" aria-label="Buscar produtos"><button type="button" class="fts-hs-close" aria-label="Fechar busca">'+XICON+'</button></form><div class="fts-hs-status" aria-live="polite"></div><ul class="fts-hs-list"></ul></div>';
  document.body.appendChild(ov);
  inp=ov.querySelector(".fts-hs-input");list=ov.querySelector(".fts-hs-list");stat=ov.querySelector(".fts-hs-status");
  inp.addEventListener("input",function(){render(inp.value)});
  inp.addEventListener("keydown",function(e){
    if(e.key==="ArrowDown"){e.preventDefault();setSel(sel+1)}
    else if(e.key==="ArrowUp"){e.preventDefault();setSel(sel-1)}
    else if(e.key==="Enter"){e.preventDefault();var t=items[sel>-1?sel:0];if(t)t.click()}
  });
  ov.querySelector(".fts-hs-close").addEventListener("click",close);
  ov.addEventListener("mousedown",function(e){if(e.target===ov)close()});
  list.addEventListener("click",function(e){
    var a=e.target.closest&&e.target.closest("a.fts-hs-item");if(!a)return;
    var u=url(parseInt(a.getAttribute("data-s"),10));
    if(same(u)){e.preventDefault();close();var i=a.getAttribute("data-i");history.replaceState(null,"",location.pathname+location.search+"#fts-produto-"+i);goTo(parseInt(i,10))}
  });
  document.addEventListener("keydown",function(e){if(e.key==="Escape")close()});
  render("");
}
function open(btn){
  build();lastBtn=btn;btn.setAttribute("aria-expanded","true");
  ov.classList.add("is-open");document.documentElement.classList.add("fts-hs-lock");
  setTimeout(function(){inp.focus();inp.select()},60);
}
function mkBtn(){
  var w=document.createElement("div");w.className="fts-hs-wrap";
  var b=document.createElement("button");b.type="button";b.className="fts-hs-btn";
  b.setAttribute("aria-label","Buscar produtos");b.setAttribute("aria-haspopup","dialog");b.setAttribute("aria-expanded","false");
  b.innerHTML=ICON;b.addEventListener("click",function(){open(b)});w.appendChild(b);return w;
}
function mount(){
  if(document.querySelector(".fts-hs-wrap"))return;
  var d=document.querySelector("#ast-desktop-header .site-header-primary-section-right");
  if(d){var m=d.querySelector(".ast-builder-menu-1"),w=mkBtn();if(m&&m.parentNode===d)d.insertBefore(w,m.nextSibling);else d.insertBefore(w,d.firstChild)}
  var mo=document.querySelector("#ast-mobile-header .site-header-primary-section-right");
  if(mo)mo.insertBefore(mkBtn(),mo.firstChild);
}
function init(){mount();fromHash();window.addEventListener("hashchange",fromHash)}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
