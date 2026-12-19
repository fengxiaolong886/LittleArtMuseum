<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="application-name" content="Little Art Museum Studio"><title>新增作品 · 小小美术馆</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f7f5ef;color:#24231e;font:16px/1.65 "Microsoft YaHei",sans-serif}header{background:#171716;color:white;display:flex;justify-content:space-between;padding:19px 5vw;gap:14px}header span{color:#edc769}
main{width:min(1320px,90vw);margin:40px auto}h1{font-size:36px;letter-spacing:.02em;margin:0 0 20px}small,p{color:#645f57}small{display:block}form{display:grid;grid-template-columns:1.4fr 1fr;gap:4vw}section{min-width:0}#left{position:sticky;top:15px;align-self:start}
button,.choose{font:inherit;cursor:pointer;padding:10px 16px;background:white;color:inherit;border:1px solid #b9b6a9;display:inline-block}button:hover,.choose:hover{border-color:#ba4723}button:disabled{opacity:.5;cursor:wait}.primary{background:#b34220;color:white;border:none;font-weight:bold}#drop{display:grid;place-items:center;min-height:50vh;border:1px dashed #aba797;background:#eae7de;text-align:center;overflow:auto;max-height:65vh}canvas{max-width:100%;max-height:64vh;touch-action:none;cursor:crosshair}#drop.large{display:block}#drop.large canvas{max-height:none;max-width:none}
input:not([type=checkbox]),select,textarea{display:block;width:100%;font:inherit;background:#fff;border:1px solid #cbc7bb;padding:10px 11px;margin-top:4px}textarea{resize:vertical}label{display:block;margin:0 0 16px}input[type=checkbox]{accent-color:#ae4220;width:17px;height:17px;vertical-align:middle}
.row{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:12px 0}.row label{margin:0}.scores{display:grid;grid-template-columns:repeat(2,1fr);gap:0 12px}fieldset{border:none;padding:0;margin:0;min-width:0}.rule{border-top:1px solid #ccc;padding-top:18px;margin-top:20px}#message{color:#963719;overflow-wrap:anywhere}#message a{color:#315844}#pending{background:#ffe8b6;padding:14px}
[hidden]{display:none!important}@media(max-width:820px){form{display:block}#left{position:static;margin-bottom:24px}#drop{min-height:27vh}header{font-size:13px}main{margin:20px auto}}

#assist{padding:20px;background:#e7ebe2;border-top:3px solid #2e584a;margin-bottom:24px}
#assist h2{font-size:21px;margin:0 0 6px}
#assist p{margin:8px 0;font-size:14px}#assist button{background:#214c3e;color:white;border:0}
#assist a{color:#245344}#assist button:disabled{opacity:.5;cursor:not-allowed}
#detect{max-height:152px;overflow:auto;display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}
#detect label{background:white;padding:4px 8px;font-size:13px;margin:0;display:flex;gap:4px;align-items:center}
#detect canvas{max-height:48px;max-width:66px;cursor:default;touch-action:auto}
#aiInfo{line-height:1.6;color:#234a3b}
#left{position:static}#left button{font-size:14px;padding:8px 12px}
#photoState{font-size:14px;margin:8px 0;color:#6d461f}
#drop:has(#source:not([hidden])) canvas{display:none}
#source{max-width:100%;max-height:64vh}
#process{background:#edeae2;padding:10px 14px;margin-top:8px}
#process label{margin:0}
</style>
<header><b>小小美术馆　 /　 本机管理</b><span id="count"></span></header>
<main><div class="row"><h1 id="heading">新增作品</h1></div>
<div id="pending" hidden>上次提交尚未确认推送成功。<button id="retry">重试发布</button></div>
<div id="mode" hidden><label>选择任务<select id="existing"><option value="">新增一幅作品</option></select></label></div>
<form>
<section id="left">
<img hidden id="previous" alt="正在补写赏析的作品" style="width:100%;max-height:74vh;object-fit:contain">
<div id="drop"><div id="empty"><strong>把作品拖到这里</strong><p>JPG、PNG 或 WebP · 仅在本机处理</p><button type="button" class="choose">选择图片</button></div><canvas hidden></canvas><img id="source" alt="原始输入，仅本机对照" hidden></div>
<input id="file" type="file" hidden accept="image/jpeg,image/png,image/webp">
<div id="process" hidden>
<div id="photoState" role="status"></div>
<div class="row"><label><input id="enhance" type="checkbox" checked> 自动校正纸面</label>
<button type="button" id="compareSource">对照原图</button>
<button type="button" id="repair">融合遮挡边缘</button></div>
<small>下方小图只在本机显示。勾选表示遮挡。未勾选的疑似图案请逐个检查，点击可遮挡。请检查竖排签名、印章和画面边缘，漏检处可直接拖框。</small>
<div id="detect"></div></div>
<div id="tools" hidden>
<div class="row"><button type="button" class="choose">换一张</button><button type="button" id="zoom">原尺寸检查</button><button type="button" id="rotate">旋转 90°</button><button type="button" id="undo">撤销遮挡</button></div>
<div class="row"><label>遮挡颜色 <input type="color" id="color" value="#f3f0e6"></label><span id="size"></span></div>
<small>在画面上拖出矩形，实色遮住姓名、印章、班级等信息。可反复框选。请仔细检查边角，原图不会被修改。</small>
</div>
</section>
<section>
<div id="assist">
<h2>AI 馆藏助手</h2>
<p id="aiInfo" role="status">选图后自动在本机整理画面并检查疑似文字、印章和人脸。未确认前不会交给 AI。</p>
<p id="duplicate" hidden></p>
<label><input type="checkbox" id="approved" disabled> 已核对全部候选和画面隐私，同意用展示副本生成草稿</label>
<button type="button" id="generate" disabled>生成题名、分类与赏析</button>
<p>仅向 Codex 发送一张长边不超过 640 px 的图。一次生成四项评分、建议和提问。相同预览优先使用本地缓存，不自动重试。</p>
<small>结果可编辑。只有下方「确认并发布」会提交到 GitHub。</small>
</div>
<fieldset id="details">
<label>公开题名<input id="title" maxlength="40" placeholder="例如　小池塘的夏天" required></label>
<label>主题<select id="topic" required><option value="">请选择主题</option></select></label>
</fieldset>
<label class="rule"><input type="checkbox" id="include"> 同时填写赏析和分数</label>
<small id="later">也可以先展出，之后在这里选择「补写赏析」。没有评分时，展馆只显示画作。</small>
<fieldset id="review" disabled hidden>
<label>赏析小标题<input id="subtitle" maxlength="60" required></label>
<label>作品赏析<textarea id="body" rows="5" maxlength="600" required></textarea></label>
<label>下次试一试<textarea id="tip" maxlength="240" required></textarea></label>
<label>给孩子的问题<textarea id="question" maxlength="120" required></textarea></label>
<div class="scores"></div><b id="sum"></b>
</fieldset>
<label class="rule"><input id="privacy" type="checkbox" required> 我已核对画面、题名、主题和选填的赏析评分，确认没有姓名、学校、联系方式等隐私信息，允许将展示副本或赏析发布到公开的 GitHub 仓库。</label>
<button class="primary" id="publish" disabled>确认并发布</button>
<p><small>不上传原文件、原文件名或拍摄信息。发布后任何人都可以查看和保存展示图。</small></p>
</section>
</form>
<div id="message" role="status"></div>
</main>
<script>
const $=s=>document.querySelector(s), canvas=$('canvas'), ctx=canvas.getContext('2d'), form=$('form')
let state, original, masks=[],start=null, angle=0, busy=false
function msg(s){$('#message').textContent=s;$('#message').scrollIntoView({block:'nearest'})}
async function api(path,payload={}){
 const r=await fetch('/'+path,{method:'POST',headers:{'Content-Type':'application/json','X-Studio':'STUDIO_KEY'},body:JSON.stringify(payload)})
 const v=await r.json()
 if(v.error){if(v.pending)pending();throw Error(v.error)}
 return v
}
function pending(){$('#pending').hidden=false;form.hidden=true;$('#mode').hidden=true}
async function init(){
 state=await api('info')
 $('#count').textContent=state.count+' 件馆藏　·　下一编号 '+state.next
 state.themes.forEach((s,i)=>$('#topic').add(new Option(s,i)))
 for(const [id,title] of state.unrated)$('#existing').add(new Option('补写赏析　'+id+'　'+title,id))
 $('#mode').hidden=!state.unrated.length
 $('#publish').disabled=false
 if(state.pending)pending()
}
function revoke(){$('#privacy').checked=false}
let source=null,auto=[],fixed=null
function invalidate(){
 revoke();$('#approved').checked=false;$('#generate').disabled=true
}
function lock(yes){
 busy=yes;form.inert=yes;$('#mode').inert=yes
}
function summary(s){$('#aiInfo').textContent=s}
function showPreview(){
 $('#source').hidden=true;$('#approved').disabled=false;$('#compareSource').textContent='对照原图'
}
function changed(){
 fixed=null;showPreview();invalidate()
 if($('#body').value)summary('画面已变化，请核对现有草稿，或按需重新生成。')
}
function showRegions(){
 const list=$('#detect');list.replaceChildren()
 auto.forEach((b,i)=>{
    const [x,y,w,h,color,kind]=b
    const sample=document.createElement('canvas')
    sample.width=w;sample.height=h
    sample.getContext('2d').drawImage(original,x,y,w,h,0,0,w,h)
    const check=document.createElement('input')
    check.type='checkbox';check.checked=b[6];b.off=!check.checked
    check.onchange=()=>{b.off=!check.checked;changed();paint()}
    const item=document.createElement('label')
    item.append(check,sample,kind+' '+(i+1));list.append(item)
 })
}
function layer(bitmap){
 const el=document.createElement('canvas')
 el.width=bitmap.width;el.height=bitmap.height
 el.getContext('2d').drawImage(bitmap,0,0);return el
}
async function bitmap(url){
 const el=new Image();el.src=url;await el.decode();return el
}
async function scan(){
 lock(true);changed()
 $('#approved').disabled=true
 $('#process').hidden=false
 $('#duplicate').hidden=true;$('#detect').replaceChildren()
 $('#photoState').textContent='正在本机处理，请稍候…'
 summary('正在本机检查画面。图片尚未发送至 AI。')
 auto=[];masks=[];angle=0;original=source
 canvas.width=source.width;canvas.height=source.height;paint()
 try{
    const result=await api('scan',{image:source.toDataURL(),enhance:$('#enhance').checked})
    if(result.image)original=layer(await bitmap(result.image))
    canvas.width=original.width;canvas.height=original.height
    auto=result.boxes
    showRegions();paint()
    const n=auto.filter(b=>!b.off).length
    $('#photoState').textContent=(result.actions.join('、')||'保留原构图与色彩')+' · 已遮挡 '+n+' 处，另有 '+(auto.length-n)+' 处待核对'
    summary('本机扫描完成。请对照原图，检查是否误遮或漏遮。可以先旋转、补框或融合，再生成草稿。')
    if(result.duplicate){
      const {number,title}=result.duplicate
      const a=document.createElement('a')
      a.href='https://fengxiaolong886.github.io/LittleArtMuseum/#work/'+number;a.target='_blank';a.rel='noreferrer'
      a.textContent='可能已收录为 '+number+'《'+title+'》，点此核对，避免重复生成。'
      $('#duplicate').replaceChildren(a);$('#duplicate').hidden=false
    }
 }catch(e){
    $('#photoState').textContent=e.message
    summary('自动识别未完成。请在本机手工遮挡所有隐私区域，确认后再生成。')
 }finally{
    $('#size').textContent=canvas.width+' × '+canvas.height+' px'
    $('#approved').disabled=false;lock(false)
 }
}
$('#compareSource').onclick=()=>{
 invalidate()
 $('#source').hidden=!$('#source').hidden
 $('#compareSource').textContent=$('#source').hidden?'对照原图':'返回展示副本'
 $('#approved').disabled=!$('#source').hidden
}
$('#enhance').onchange=()=>{
 if((masks.length||angle||fixed||auto.some(b=>b.off))&&!confirm('重新扫描会重置旋转和遮挡，确定继续？')){
   $('#enhance').checked=!$('#enhance').checked;return
 }
 scan()
}
function regions(){
 return [...auto.filter(b=>!b.off).map(b=>{
   let [x,y,w,h]=b,H=original.height,W=original.width
   for(let i=0;i<angle;i++){[x,y,w,h]=[H-y-h,x,h,w];[W,H]=[H,W]}
   return [x,y,w,h]
 }),...masks.map(b=>b.slice(0,4))]
}
$('#repair').onclick=async()=>{
 const boxes=regions()
 if(!boxes.length){$('#photoState').textContent='请先选择要遮挡的区域。';return}
 showPreview();invalidate();$('#approved').disabled=false
 if(fixed){fixed=null;paint();$('#photoState').textContent='已恢复实色遮挡。';return}
 lock(true)
 try{
   const r=await api('repair',{image:canvas.toDataURL(),regions:boxes})
   fixed=await bitmap(r.image);paint()
   $('#photoState').textContent='已用周围颜色填补选区。请检查细节，必要时恢复实色遮挡。'
 }catch(e){$('#photoState').textContent=e.message}
 finally{lock(false)}
}
$('#approved').onchange=()=>{$('#generate').disabled=!$('#approved').checked}
$('#generate').onclick=async()=>{
 const existing=$('#existing').value
 if(busy||!$('#approved').checked||(!existing&&!original))return
 if(($('#title').value||$('#topic').value||$('#body').value||$('#subtitle').value||$('#tip').value||$('#question').value||scores().some(Number.isFinite))&&!confirm('生成草稿将替换已填写的资料，继续吗？'))return
 lock(true);revoke();summary('正在生成，请保持窗口打开。不会自动发布。')
 try{
   const r=await api('draft',{existing,checked:true,image:existing?null:canvas.toDataURL()})
   const a=r.draft
   if(!existing){$('#title').value=a.title;$('#topic').value=a.topic}
   $('#include').checked=true;toggle()
   $('#subtitle').value=a.heading
   for(const k of ['body','tip','question'])$('#'+k).value=a[k]
   document.querySelectorAll('.scores input').forEach((el,i)=>el.value=a.scores[i])
   $('.scores').oninput()
   summary((r.cached?'已复用本机缓存，未再次调用 AI。':'已生成可编辑草稿。')+' 总分 '+a.scores.reduce((x,y)=>x+y,0)+' / 100。请核对画面、题名、文字与评分，尚未发布。')
   invalidate()
 }catch(e){summary(e.message+' 未发布，可手动填写。')}
 finally{lock(false)}
}
function toggle(){
 const editing=!!$('#existing').value
 $('#heading').textContent=editing?'补写赏析':'新增作品'
 $('#process').hidden=editing||!source
 $('#drop').hidden=$('#details').disabled=$('#details').hidden=editing
 $('#previous').hidden=!editing
 if(editing)$('#previous').src='/art/'+$('#existing').value+'.webp'

 $('#include').disabled=editing
 if(editing)$('#include').checked=true
 $('#review').disabled=$('#review').hidden=!$('#include').checked
 $('#later').hidden=$('#include').checked
 revoke()
}
$('#existing').onchange=()=>{form.reset();original=null;masks=[];$('#empty').hidden=false;canvas.hidden=$('#tools').hidden=true;$('#sum').textContent='';source=null;fixed=null;auto=[];showPreview();invalidate();$('#duplicate').hidden=true;$('#approved').disabled=!$('#existing').value;summary($('#existing').value?'当前为已公开作品，可补写赏析。':'选图后自动进行本机检查。');toggle()}
$('#include').onchange=toggle
form.oninput=e=>{if(e.target!==$('#privacy'))revoke()}
for(const name of ['创意表达','画面构成','色彩关系','技法控制']){
 const label=document.createElement('label');label.textContent=name+' / 25'
 const input=document.createElement('input')
 Object.assign(input,{type:'number',min:0,max:25,step:1,required:true})
 label.append(input);$('.scores').append(label)
}
const scores=()=>Array.from(document.querySelectorAll('.scores input'),el=>el.valueAsNumber)
$('.scores').oninput=()=>{const n=scores().reduce((a,b)=>a+b,0);$('#sum').textContent=Number.isFinite(n)?'总分 '+n+' / 100':''}
function paint(draft){
 ctx.clearRect(0,0,canvas.width,canvas.height)
 ctx.save();ctx.translate(canvas.width/2,canvas.height/2);ctx.rotate(angle*Math.PI/2)
 ctx.drawImage(original,-original.width/2,-original.height/2)
 for(const b of auto)if(!b.off){const [x,y,w,h,c]=b;ctx.fillStyle=c;ctx.fillRect(x-original.width/2,y-original.height/2,w,h)}
 ctx.restore()
 $('#repair').textContent=fixed?'恢复实色遮挡':'融合遮挡边缘'
 if(fixed&&!draft){ctx.clearRect(0,0,canvas.width,canvas.height);ctx.drawImage(fixed,0,0);return}
 for(const [x,y,w,h,c] of draft?[...masks,draft]:masks){ctx.fillStyle=c;ctx.fillRect(x,y,w,h)}
}
async function load(file){
 if(!file||busy)return
 if(original&&!confirm('更换图片将清空本次资料，确定继续？'))return
 lock(true);invalidate()
 try{
 if(!['image/jpeg','image/png','image/webp'].includes(file.type))throw Error()
 const bitmap=await createImageBitmap(file,{imageOrientation:'from-image'})
 const scale=Math.min(1,2400/Math.max(bitmap.width,bitmap.height))
 original=document.createElement('canvas')
 original.width=canvas.width=Math.round(bitmap.width*scale)
 original.height=canvas.height=Math.round(bitmap.height*scale)
 const c=original.getContext('2d');c.imageSmoothingQuality='high';c.drawImage(bitmap,0,0,canvas.width,canvas.height);bitmap.close()
 form.reset();$('#sum').textContent='';source=original;$('#source').src=source.toDataURL()
 start=null;toggle()
 $('#empty').hidden=true;canvas.hidden=$('#tools').hidden=false
 $('#size').textContent='长边 '+Math.max(canvas.width,canvas.height)+' px'
 $('#message').textContent=''
 await scan()
 }catch{msg('无法读取这张图片，请选择 JPG、PNG 或 WebP。')}
 finally{lock(false)}
}
document.querySelectorAll('.choose').forEach(el=>el.onclick=()=>$('#file').click())
$('#file').onchange=e=>{load(e.target.files[0]);e.target.value=''}
$('#drop').ondragover=e=>e.preventDefault()
$('#drop').ondrop=e=>{e.preventDefault();load(e.dataTransfer.files[0])}
$('#zoom').onclick=()=>{$('#zoom').textContent=$('#drop').classList.toggle('large')?'适应窗口':'原尺寸检查'}
$('#rotate').onclick=()=>{
 changed();masks=masks.map(([x,y,w,h,c])=>[canvas.height-y-h,x,h,w,c])
 angle=(angle+1)%4
 const w=canvas.width;canvas.width=canvas.height;canvas.height=w;$('#size').textContent=canvas.width+' × '+canvas.height+' px'
 paint();revoke()
}
$('#undo').onclick=()=>{changed();masks.pop();paint()}
function position(e){
 const r=canvas.getBoundingClientRect()
 return [Math.round((e.clientX-r.x)*canvas.width/r.width),Math.round((e.clientY-r.y)*canvas.height/r.height)]
}
function rect(e){
 const [x,y]=position(e),[a,b]=start
 return [Math.min(x,a),Math.min(y,b),Math.abs(x-a),Math.abs(y-b),$('#color').value]
}
canvas.onpointerdown=e=>{if(e.isPrimary){start=position(e);canvas.setPointerCapture(e.pointerId);revoke()}}
canvas.onpointermove=e=>{if(start&&e.isPrimary)paint(rect(e))}
canvas.onpointerup=e=>{if(start&&e.isPrimary){const m=rect(e);if(m[2]&&m[3]){changed();masks.push(m)}start=null;paint()}}
canvas.onpointercancel=()=>{start=null;paint()}
async function submit(data){
 if(busy)return
 busy=true;form.inert=true;$('#mode').inert=true;$('#retry').disabled=true
 msg('正在提交到 GitHub，请保持窗口打开…')
 try{
 const result=await api('publish',data)
 form.hidden=$('#pending').hidden=$('#mode').hidden=true
 $('#heading').textContent='已推送至 GitHub'
 msg('Pages 更新需要一些时间。')
 const a=document.createElement('a');a.href=result.link;a.target='_blank';a.rel='noopener';a.textContent='查看公开作品 ↗'
 const again=document.createElement('button');again.textContent='继续新增';again.onclick=()=>location.reload()
 $('#message').append(a,document.createElement('p'),again)
 }catch(e){msg(e.message+' 如连接中断，请重新启动本机管理页并刷新。')}
 finally{busy=false;form.inert=false;$('#mode').inert=false;$('#retry').disabled=false}
}
form.onsubmit=e=>{
 e.preventDefault()
 const existing=$('#existing').value
 if(!existing&&!$('#source').hidden)return msg('请返回展示副本后核对隐私。')
 if(busy)return
 if(!existing&&!original)return msg('请先选择图片。')
 const review=$('#include').checked?{heading:$('#subtitle').value,body:$('#body').value,tip:$('#tip').value,question:$('#question').value,scores:scores()}:null
 const label=existing?'编号 '+existing+' 的赏析':'《'+$('#title').value+'》 · '+state.themes[Number($('#topic').value)]
 const grade=review?' · '+review.scores.reduce((a,b)=>a+b,0)+' / 100':' · 暂无赏析'
 if(!confirm('将公开发布 '+label+grade+'。确认继续？'))return
 submit({existing,review,number:state.next,title:$('#title').value,topic:Number($('#topic').value),confirmed:$('#privacy').checked,image:existing?null:canvas.toDataURL('image/png')})
}
$('#retry').onclick=()=>submit({retry:true})
init().catch(()=>msg('连接失败，请重新启动本机管理页。'))
</script></html>
