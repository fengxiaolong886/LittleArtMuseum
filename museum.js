const $=s=>document.querySelector(s), main=$('main'), viewer=$('#viewer')
const works=catalog.map(([id,title,t,w,h])=>({id,title,t,w,h}))
const byId=Object.fromEntries(works.map(a=>[a.id,a]))
const ids=works.map(a=>a.id)
const covers=['030','003','104','095','093','014']
const features=[
 ['月亮从哪里升起？','从桥下的倒影，到星空里的小镇，找找月亮每一次出现的位置。',['003','008','024','059','088']],
 ['沿着屋檐去旅行','从一扇窗开始，循着蓝瓦、石阶和巷子，走到整座山城的灯火里。',['052','064','096','099','100','104']],
 ['一双翅膀的旅行','看一看，画笔怎样用几根线条、一团墨色，让小鸟飞起来。',['080','011','102','097','098']]]
const shapes={left:'M20 12H4m7-7-7 7 7 7',right:'M4 12h16m-7-7 7 7-7 7',search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0m-2 5 6 6',heart:'M12 21 3 12C-3 4 7 0 12 7 17 0 27 4 21 12Z',close:'M4 4l16 16M4 20 20 4',compare:'M3 5h7v14H3ZM14 5h7v14h-7Z',zoom:'M4 12h16M12 4v16',minus:'M4 12h16',full:'M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6',filter:'M2 6h4m4 0h12M2 12h12m4 0h4M2 18h6m4 0h10M10 6a2 2 0 1 1-4 0 2 2 0 1 1 4 0M18 12a2 2 0 1 1-4 0 2 2 0 1 1 4 0M12 18a2 2 0 1 1-4 0 2 2 0 1 1 4 0',menu:'M2 4h20M2 12h20M2 20h20',up:'M4 20 20 4M6 4h14v14'}
const icon=k=>`<svg aria-hidden="true" viewBox="0 0 24 24"><path d="${shapes[k]}"/></svg>`
const btn=(action,k,label)=>`<button class="circle" data-do="${action}" aria-label="${label}" title="${label}">${icon(k)}</button>`
const pic=(id,big=false)=>`<img ${big?'':'loading="lazy"'} draggable="false" src="${big?'art':'thumb'}/${id}.webp" alt="${byId[id].title}">`
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;')
const clean=s=>[...new Set(s.split(',').filter(id=>ids.includes(id)))]
let timer,slide,current=[],index=0,cover=0,wall=0,route,arg,show=[],pair=[],saved=[],rooms=[],room=-1
function toast(msg){$('#note').textContent=msg;clearTimeout(timer);timer=setTimeout(()=>$('#note').textContent='',2700)}
try{
 saved=clean(localStorage.getItem('lam.likes')||'')
 rooms=JSON.parse(localStorage.getItem('lam.rooms')||'[]')
}catch{toast('浏览器已限制本地保存')}
function save(){
 try{localStorage.setItem('lam.likes',saved.join());localStorage.setItem('lam.rooms',JSON.stringify(rooms))}
 catch{toast('本次更改只能在当前页面保留')}
}
function like(id){return `<button class="like ${saved.includes(id)?'on':''}" aria-label="收藏《${byId[id].title}》" aria-pressed="${saved.includes(id)}" data-do="like:${id}">${icon('heart')}</button>`}
function grid(list,editing=false){
 current=list.slice()
 return list.length?`<div class="grid">${list.map((id,i)=>`<article><button class="tile" data-do="open:${id}"><span>${pic(id)}</span>${byId[id].title}</button>${like(id)}
 ${editing?`<div class="actions">${i?btn('move:'+i+':-1','left','前移'):''}${i<list.length-1?btn('move:'+i+':1','right','后移'):''}<button data-do="remove:${i}">移出展览</button></div>`:''}</article>`).join('')}</div>`:'<p class="empty">这里还没有作品。<a href="#all">浏览全部馆藏 ↗</a></p>'
}
function search(q=''){return `<form id="search"><input type="search" aria-label="搜索馆藏" value="${esc(q)}" placeholder="搜索作品、主题或编号"><button aria-label="搜索">${icon('search')}</button></form>`}
function banner(){
 let id=covers[cover]
 $('.hero').innerHTML=`<button class="painting" data-do="open:${id}" aria-label="查看完整画作《${byId[id].title}》">${pic(id,true)}</button>
 <h1><svg viewBox="0 0 900 136" role="img" aria-label="Collection"><text x="-6" y="127" textLength="906" lengthAdjust="spacingAndGlyphs">COLLECTION</text></svg></h1>
 <form id="search">
 <div class="dock"><button aria-label="搜索">${icon('search')}</button><button type="button" data-do="filter" aria-expanded="false" aria-label="按主题筛选">${icon('filter')}</button></div>
 <input type="search" aria-label="搜索馆藏" placeholder="搜索全部 ${ids.length} 件馆藏作品">
 <div id="options" hidden><a href="#all">全部馆藏</a>${themes.map((t,i)=>`<a href="#theme/${i}">${t}</a>`).join('')}</div></form>`
}
function home(){
 main.innerHTML=`<section class="hero"></section><section class="wrap">
 <div class="line"><h2>按主题探索</h2><a href="#all">全部作品 ${icon('right')}</a></div>
 <div class="themes">${['095','104','098','005','086','040'].map((id,t)=>`<a href="#theme/${t}">${pic(id)}<div><small>${works.filter(a=>a.t===t).length} 件作品</small><h3>${themes[t]} ${icon('up')}</h3></div></a>`).join('')}</div>
 <h2>画里的故事</h2><div class="stories">${features.map(([title,text,list],i)=>`<a href="#story/${i}">${pic(list.at(-1))}<h3>${title}</h3><p>${text}</p></a>`).join('')}</div></section>
 <a class="strip" href="#hall"><div><small>VIRTUAL GALLERY</small><h2>走进虚拟展厅 ${icon('up')}</h2></div></a>`
 current=covers.slice();banner()
}
function browse(){
 const t=route==='theme'&&/^\d+$/.test(arg)&&themes[Number(arg)]?Number(arg):-1
 const q=route==='search'?arg:''
 main.innerHTML=`<section class="wrap"><small>COLLECTION</small><h1>${t<0?'全部馆藏':themes[t]}</h1>${search(q)}
 <div class="filters">${['全部',...themes].map((s,i)=>`<a class="${t===i-1?'active':''}" href="#${i?'theme/'+(i-1):'all'}">${s}</a>`).join('')}</div><div id="results"></div></section>`
 function results(q){
 const list=works.filter(a=>(t<0||a.t===t)&&q.trim().split(/\s+/).every(word=>(a.title+themes[a.t]+a.id).includes(word))).map(a=>a.id)
 $('#results').innerHTML=`<div class="line"><strong>${list.length} 件作品</strong>${list.length?'<button data-do="play">自动播放　▷</button>':''}</div>`+grid(list)
 }
 results(q);$('#search input').oninput=e=>results(e.target.value)
}
function stage(id){return `<div class="stage">${pic(id,true)}<div class="tools">${btn('minus','minus','缩小')}<button data-do="reset">100%</button>${btn('zoom','zoom','放大')}</div></div>`}
function enableZoom(el){
 const img=el.querySelector('img'),points=new Map()
 let z=1,x=0,y=0,dist=0
 function draw(){
 const fit=Math.min(el.clientWidth/img.naturalWidth,el.clientHeight/img.naturalHeight)
 const limit=(v,w)=>Math.min(w,Math.max(-w,v))
 if(img.naturalWidth){
 x=limit(x,Math.max(0,(img.naturalWidth*fit*z-el.clientWidth)/2))
 y=limit(y,Math.max(0,(img.naturalHeight*fit*z-el.clientHeight)/2))}
 img.style.transform=`translate(${x}px,${y}px) scale(${z})`
 el.querySelector('[data-do=reset]').textContent=Math.round(z*100)+'%'
 }
 function zoom(f,e){
 const b=el.getBoundingClientRect(),next=Math.min(8,Math.max(1,z*f))
 x=x*next/z+(e?e.clientX-b.left-b.width/2:0)*(1-next/z)
 y=y*next/z+(e?e.clientY-b.top-b.height/2:0)*(1-next/z)
 z=next;draw()
 }
 el.change=k=>zoom(k==='zoom'?1.5:k==='minus'?1/1.5:0)
 el.onwheel=e=>{e.preventDefault();zoom(e.deltaY<0?1.2:1/1.2,e)}
 el.ondblclick=e=>{if(e.target===img)zoom(z>1?0:2,e)}
 el.onpointerdown=e=>{if(e.target.closest('button'))return;points.set(e.pointerId,e);el.setPointerCapture(e.pointerId)}
 el.onpointermove=e=>{
 const p=points.get(e.pointerId);if(!p)return
 points.set(e.pointerId,e)
 if(points.size===2){const [a,b]=points.values(),d=Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY);if(dist)zoom(d/dist);dist=d}
 else{x+=e.clientX-p.clientX;y+=e.clientY-p.clientY;draw()}
 }
 el.onlostpointercapture=e=>{points.delete(e.pointerId);dist=0}
}
const criteria=['创意表达','画面构成','色彩关系','技法控制']
let reading=false
function reviewPanel(id){
 if(!reviews[id])return ""
 const r=reviews[id],total=r.scores.reduce((a,b)=>a+b,0)
 return `<aside id="reading" tabindex="0" aria-label="作品赏析" ${reading?'':'hidden'}>
 <small>馆藏细读　 /　 ${id}</small>
 <h2>${r.heading}</h2>
 <div class="grade"><span>作品评分</span><strong>${total}<span> / 100</span></strong></div>
 <div class="marks">${criteria.map((name,i)=>`<div>${name} <b>${r.scores[i]}</b></div>`).join('')}</div>
 <p>${r.body}</p>
 <h3>下次试一试</h3><p>${r.tip}</p>
 <h3>给孩子的问题</h3><p>${r.question}</p>
 <div class="scope">AI 辅助赏析 · 每项 25 分。仅依据展示画面，未按年龄分级。评分不代表孩子的能力或潜力。</div></aside>`
}
function view(i){
 index=(i+current.length)%current.length
 const id=current[index],a=byId[id]
 if(!reviews[id])reading=false
 if(route==='work'&&!slide)history.replaceState(null,'','#work/'+id)
 viewer.innerHTML=`<div class="bar"><div>${a.title}　<small>${index+1} / ${current.length}</small></div>${like(id)}${btn('compare:'+id,'compare','并排比较')}${btn('full','full','全屏')}${btn('close','close','关闭')}</div>
 <div class="canvas">${stage(id)}${reviewPanel(id)}</div><div class="bar bottom">${btn('back','left','上一幅')}<button ${reviews[id]?"":"hidden"} data-do="read" aria-expanded="${reading}" aria-controls="reading">${reading?'收起赏析':'作品赏析'}</button><button data-do="play">${slide?'暂停':'自动播放'}</button>${btn('forward','right','下一幅')}</div>`
 if(!viewer.open)viewer.showModal()
 enableZoom($('#viewer .stage'))
}
function compare(){
 pair=clean(arg)
 for(const id of ['059','003'])if(pair.length<2&&!pair.includes(id))pair.push(id)
 pair=pair.slice(0,2)
 main.innerHTML=`<section class="wrap"><div class="line"><h1>并排比较</h1><button data-do="swap">交换位置 ⇄</button></div>
 <div class="pair">${pair.map((id,i)=>`<div><select aria-label="选择作品 ${i+1}" data-side="${i}">${works.map(a=>`<option value="${a.id}" ${id===a.id?'selected':''}>${a.id}　${a.title}</option>`).join('')}</select>${stage(id)}</div>`).join('')}</div><p>双击或双指缩放，放大后拖动画面。两侧可以独立调整。</p></section>`
 document.querySelectorAll('.stage').forEach(enableZoom)
}
function library(){
 room=rooms[arg]&&/^\d+$/.test(arg)?Number(arg):-1
 const r=rooms[room]
 main.innerHTML=`<section class="wrap"><small>MY COLLECTION</small><h1>我的收藏</h1>
 <p>收藏和展览仅保存在此浏览器。新建展览会选入当前收藏，你也可以继续增减作品。</p>
 <form id="create"><input required maxlength="32" placeholder="给展览起个名字" aria-label="展览名称"><button class="solid">新建展览</button></form>
 <div class="filters"><a href="#mine" class="${r?'':'active'}">全部收藏 (${saved.length})</a>${rooms.map((v,i)=>`<a class="${room===i?'active':''}" href="#mine/${i}">${esc(v.name)}</a>`).join('')}</div>
 ${r?`<div class="line"><h3>${esc(r.name)}</h3><button data-do="delete">删除展览</button></div>
 <select id="append" aria-label="添加作品"><option value="">＋ 从馆藏添加作品</option>${works.filter(a=>!r.list.includes(a.id)).map(a=>`<option value="${a.id}">${a.title}</option>`).join('')}</select>`:''}
 ${(r?r.list:saved).length?'<div class="actions"><button class="solid" data-do="enter">进入展厅 ↗</button><button data-do="play">自动播放 ▷</button><button data-do="share">复制展览链接</button></div>':''}
 ${grid(r?r.list:saved,!!r)}</section>`
}
function hall(){
 let story=route==='story'&&/^\d$/.test(arg)?features[arg]:null
 show=story?story[2]:clean(arg)
 if(!show.length)show=features.flatMap(f=>f[2])
 current=show.slice()
 main.innerHTML=`<section class="wrap exhibit"><small>VIRTUAL GALLERY</small><h1>${story?story[0]:'虚拟展厅'}</h1>
 <p>${story?story[1]:'点选墙上的画，近距离看细节。'}</p></section>
 <div id="wall"></div><section class="wrap"><div class="actions"><button class="solid" data-do="play">自动播放　▷</button><button data-do="share">复制展览链接</button><a href="#mine">自己策展 ↗</a></div>${grid(show)}</section>`
 drawWall()
}
function drawWall(){
 const count=matchMedia('(max-width:760px)').matches?1:3,n=Math.ceil(show.length/count)
 wall=(wall+n)%n
 $('#wall').innerHTML=`<div class="room">${show.slice(wall*count,(wall+1)*count).map(id=>`<button data-do="open:${id}">${pic(id,true)}<span>${byId[id].title}</span></button>`).join('')}</div><div class="actions">${btn('wall:-1','left','上一面墙')}${wall+1} / ${n}${btn('wall:1','right','下一面墙')}</div>`
}
function manage(){
 main.innerHTML=`<section class="wrap"><small>LITTLE ART MUSEUM　 /　 STUDIO</small>
 <h1>新增作品</h1>
 <p>仅限馆主在项目电脑上操作。公开网页不接收照片。</p>
 <h3>先启动本机管理页</h3>
 <p>打开 LittleArtMuseum 项目文件夹，双击「新增作品.cmd」。管理页会自动打开，操作期间请保留启动窗口。</p>
 <div class="actions"><a class="solid" href="http://127.0.0.1:18761/" target="_blank" rel="noopener noreferrer">已启动，进入管理页 ↗</a><a href="#all">浏览馆藏</a></div>
 <p>选图后，本机会整理画面并标出可能的隐私区域。核对后可使用 AI 生成题名、主题、赏析和评分。只有确认发布后，展示副本和审核过的文字才会进入公开仓库。</p></section>`
}
function render(){
 viewer.close()
 let [key,value='']=location.hash.slice(1).split('/')
 try{arg=decodeURIComponent(value)}catch{arg=''}
 route=key||'home';wall=0
 const pages={manage,work:browse,home,all:browse,theme:browse,search:browse,compare,mine:library,hall,story:hall}
 if(!Object.hasOwn(pages,route))route='home'
 document.body.className=route
 $('header').innerHTML=`<a class="brand" href="#home"><img src="sun.svg" alt=""><span>小小美术馆<small>LITTLE ART MUSEUM</small></span></a>
 <nav>${[['home','探索'],['all','全部馆藏'],['hall','虚拟展厅'],['compare','并排比较']].map(([k,s])=>`<a href="#${k}" class="${route===k?'active':''}">${s}</a>`).join('')}</nav>
 <a class="mineLink" href="#mine">${icon('heart')} 我的收藏</a>${btn('menu','menu','导航菜单')}`
 $('header').classList.remove('expanded')
 if(route==='home')$('header').innerHTML=`
 ${btn('menu','menu','导航菜单')}
 <a class="start" href="#home" data-do="top">‹　首页</a><a href="#all">发现</a><a href="#story/0">艺术探索</a>
 <a class="duo" href="#compare">并排比较</a><a class="mineLink" href="#mine">我的收藏</a><a class="visit" href="#hall">进入虚拟展厅</a>
 <nav><strong>小小美术馆</strong><a href="#all">全部馆藏</a><a href="#compare">并排比较</a><a href="#mine">我的收藏</a><a href="#hall">虚拟展厅</a>
 <button data-do="themes">按主题探索</button><button data-do="stories">画里的故事</button>
 <button data-do="next">更换封面 →</button><a href="#manage">＋ 新增作品</a></nav>`
 pages[route]()
 if(route==='work'&&ids.includes(arg)){reading=true;view(current.indexOf(arg))}
 document.title=(route==='home'?'COLLECTION':main.querySelector('h1')?.innerText||'馆藏')+' · 小小美术馆'
 scrollTo(0,0)
}
document.onsubmit=e=>{
 e.preventDefault()
 const v=e.target.querySelector('input').value.trim()
 if(e.target.id==='search'&&route==='theme'){e.target.querySelector('input').blur();return}
 if(e.target.id==='search'){location.hash=v?'search/'+encodeURIComponent(v):'all';return}
 if(!v)return toast('请填写展览名称')
 rooms.push({name:v,list:saved.slice()});save();location.hash='mine/'+(rooms.length-1)
}
document.onchange=e=>{
 const el=e.target
 if(el.id==='append'&&el.value){rooms[room].list.push(el.value);save();library()}
 if(el.dataset.side){
 const i=Number(el.dataset.side)
 if(pair[1-i]===el.value)pair.reverse()
 else pair[i]=el.value
 location.hash='compare/'+pair.join()
 }
}
function stop(){clearInterval(slide);slide=null}
viewer.onclose=()=>{stop();reading=false}
document.onclick=async e=>{
 const b=e.target.closest('[data-do]')
 if(route==='home'){
 if(!e.target.closest('[data-do=menu]'))$('header').classList.remove('expanded')
 if(!e.target.closest('[data-do=filter]'))hideFilters()
 }
 if(!b)return
 const [k,id,d]=b.dataset.do.split(':')
 switch(k){
 case 'filter':{
 const panel=$('#options');panel.hidden=!panel.hidden
 b.setAttribute('aria-expanded',String(!panel.hidden));break}
 case 'themes':case 'stories':$('.'+k).previousElementSibling.scrollIntoView({behavior:'smooth'});break
 case 'top':scrollTo(0,0);break
 case 'menu':$('header').classList.toggle('expanded');break
 case 'prev':case 'next':cover=(cover+(k==='prev'?-1:1)+covers.length)%covers.length;banner();break
 case 'read':{
 const panel=$('#reading')
 if(slide){stop();$('#viewer [data-do=play]').textContent='自动播放'}
 reading=!reading
 panel.hidden=!reading
 b.textContent=reading?'收起赏析':'作品赏析'
 b.setAttribute('aria-expanded',String(reading))
 if(reading)panel.scrollTop=0
 $('#viewer .stage').change('reset')
 break}
 case 'open':view(current.indexOf(id));break
 case 'back':case 'forward':view(index+(k==='back'?-1:1));break
 case 'like':
 saved=saved.includes(id)?saved.filter(a=>a!==id):[...saved,id];save()
 document.querySelectorAll('[data-do="like:'+id+'"]').forEach(el=>el.outerHTML=like(id))
 if(route==='mine'&&!viewer.open)library()
 break
 case 'close':viewer.close();break
 case 'full':
 try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{viewer.classList.toggle('immersive')}
 break
 case 'compare':location.hash='compare/'+[id,works.find(a=>a.id!==id&&a.t===byId[id].t).id];viewer.close();break
 case 'swap':location.hash='compare/'+pair.reverse().join();break
 case 'zoom':case 'reset':case 'minus':b.closest('.stage').change(k);break
 case 'play':
 reading=false
 if(!current.length)return
 if(slide)stop();else slide=setInterval(()=>view(index+1),5500)
 view(viewer.open?index:0);break
 case 'wall':wall+=Number(id);drawWall();break
 case 'move':{
 const list=rooms[room].list,i=Number(id),j=i+Number(d)
 ;[list[i],list[j]]=[list[j],list[i]];save();library();break}
 case 'remove':rooms[room].list.splice(+id,1);save();library();break
 case 'delete':if(confirm('确认删除此展览？收藏会保留。')){rooms.splice(room,1);save();location.hash='mine'}break
 case 'enter':location.hash='hall/'+current.join();break
 case 'share':{
 const url=location.href.split('#')[0]+'#hall/'+current.join()
 try{await navigator.clipboard.writeText(url);toast('已复制链接，仅包含作品编号')}catch{prompt('复制展览链接',url)}break}
 }
}
viewer.addEventListener('close',()=>{
 if(document.fullscreenElement)document.exitFullscreen()
 if(route==='mine')library()
 if(route==='work'&&!viewer.open){route='all';history.replaceState(null,'','#all')}
})
function hideFilters(){
 if(!$('#options'))return
 $('#options').hidden=true
 $('[data-do=filter]').setAttribute('aria-expanded','false')
}
document.onkeydown=e=>{
 if(e.key==='Escape'){hideFilters();$('header').classList.remove('expanded')}
 if(!viewer.open)return
 if(e.key==='ArrowRight')view(index+1)
 if(e.key==='ArrowLeft')view(index-1)
}
window.onhashchange=render
matchMedia('(max-width:760px)').onchange=()=>{if($('#wall'))drawWall()}
render()
