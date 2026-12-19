const $=id=>document.getElementById(id),upper=location.hash==='#top'
let s={v:[0,75,75,0],guide:false,swap:false,focus:1,pad:false,modal:false,yes:true,tip:false,msg:0,speed:2,run:true},saved,tipTimer,last=0,pending=null,waiting=0
const labels=['master','r1','r2','reset','save','language','swap'],presets=[0,50,75,100,115]
function send(k){DDS.input(k)}
for(const b of document.querySelectorAll('button'))b.onclick=()=>send(b.id)
for(const i of [1,2]){
 $('r'+i).oninput=e=>send('v'+i+'_'+e.target.value)
 for(const n of presets){
  let b=document.createElement('button');b.onclick=()=>send('v'+i+'_'+n);$('p'+i).append(b)
 }
}
function init(str){s.v=str.split(' ').map(Number);saved=str;sync()}
function sync(){render(s);DDS.mirror(JSON.stringify(s))}
function render(a){
 s=a;let [on,t,b,en]=a.v,txt=(zh,eng)=>en?eng:zh,show=upper===a.swap
 $('controls').hidden=!show;$('test').hidden=show
 $('title').textContent=txt('拖影补偿','Overdrive')
 $('language').textContent=en?'中文':'EN'
 $('swap').textContent=txt('Y  换屏','Y  Swap')
 $('master').textContent=on?txt('已开启','On'):txt('已关闭','Off')
 $('master').classList.toggle('active',!!on)
 for(let i of [1,2]){
  $('name'+i).textContent=i===1?txt('上屏','Top'):txt('下屏','Bottom')
  $('r'+i).setAttribute('aria-label',$('name'+i).textContent)
  $('r'+i).value=a.v[i];$('o'+i).textContent=a.v[i]+'%'
  Array.from($('p'+i).children).forEach((btn,j)=>{
   const mode=txt(['关闭','柔和','标准','快速','极速'],['Off','Soft','Normal','Fast','Max'])[j]
   const sub=txt(['原厂效果','日常使用','RPG · 模拟器','动作 · 横版','留意反拖影'],['Stock','Daily','RPG · Emu','Action','Halo risk'])[j]
   btn.innerHTML=mode+'<small>'+sub+'</small>'
   btn.classList.toggle('active',presets[j]===a.v[i])
  })
 }
 $('guide').textContent=txt('说明','Guide')
 $('guideBox').hidden=!s.guide||!show
 $('guideTitle').textContent=txt('如何选择补偿强度','Choosing a preset')
 $('back').textContent=txt('B 返回','B Back')
 const modes=txt(['关闭','柔和','标准','快速','极速'],['Off','Soft','Normal','Fast','Max'])
 const tips=txt(['保留原厂效果，方便对比','日常操作、阅读和菜单滚动','RPG、模拟器，建议先试这档','动作、横版游戏，画面快速移动','快速档仍有拖影时试用，可能反拖影'],['Stock response for comparison','Daily use, reading and menus','Start here for RPGs and emulators','Action games and side-scrollers','Try if Fast still blurs. Watch for halos.'])
 $('table').innerHTML=modes.map((m,j)=>'<div><b>'+m+'</b><span>'+presets[j]+'%</span><span>'+tips[j]+'</span></div>').join('')
 $('note').textContent=txt('打开总开关，从标准档开始。左右滑动测试图，尾巴明显就升一档。若边缘多出亮线或暗线，说明补偿过强，请降一档。两屏可分开选，满意后点「保存配置」。','Turn OD on and start at Normal. Swipe the chart. If trails remain, go up one step. Bright or dark outlines mean too much correction. Step down. Tune each screen, then save.')
 $('save').textContent=txt('保存配置','Save profile');$('reset').textContent=txt('恢复默认','Reset')
 $('message').textContent=txt(['已读取配置','预览中 · 未保存','已保存 · 开机应用','写入失败，请重试','正在保存…'],['Profile loaded','Unsaved preview','Saved for boot','Write failed','Saving…'])[a.msg]
 $('help').textContent=txt('↑↓ 选择　←→ 调节　A 确认　START 说明　X 退出　B×2 退出','↑↓ Select   ←→ Adjust   A OK   START Guide   X Exit   B ×2 Quit')
 labels.forEach((id,i)=>$(id).classList.toggle('focus',a.pad&&i===a.focus&&!a.modal))
 $('testname').textContent=upper?txt('上屏运动测试','Top motion test'):txt('下屏运动测试','Bottom motion test')
 $('level').textContent=on&&a.v[upper?1:2]?'OD  '+a.v[upper?1:2]+'%':txt('补偿关闭','OD Off')
 $('exit').textContent=txt('X 退出','X Exit')
 $('drag').textContent=txt('左右滑动测试 · L/R 调速','Swipe to test · L/R speed')
 $('play').textContent=a.run?txt('暂停','Pause'):txt('播放','Play')
 $('speed').textContent=[0.5,1,1.5,2,3][a.speed]+'×'
 $('shade').hidden=!a.modal||!show;$('hint').hidden=!a.tip||!show
 $('hint').textContent=txt('再按一次 B 退出','Press B again to exit')
 $('ask').textContent=txt('退出拖影测试？','Exit motion test?')
 $('yes').textContent=txt('退出','Exit');$('no').textContent=txt('取消','Cancel')
 $('yes').classList.toggle('focus',a.yes);$('no').classList.toggle('focus',!a.yes)
 if(!show&&!anim)anim=requestAnimationFrame(frame)
}
function apply(op){
 if(waiting){pending=op;return}
 const value=s.v.join(' ')
 last=DDS.send(op+' '+value)
 if(last<0){s.msg=3;return}
 if(op==='save'){
  s.msg=4;waiting=last
  saved=value
  setTimeout(()=>{if(waiting===last&&waiting)ack(waiting,false)},4500)
 }
}
function ack(n,ok){
 if(n===waiting&&waiting){
  waiting=0;s.msg=ok?(s.v.join(' ')===saved?2:1):3
  if(pending){const next=pending;pending=null;apply(next)}
 }else if(!ok&&n===last)s.msg=3
 sync()
}
function handle(k){
 if(s.guide){
  if(['B','back','guide','A'].includes(k)){s.guide=false;sync();return}
  if(k==='Y'){s.swap=!s.swap;sync();return}
  if(k!=='X')return
  s.guide=false
 }
 if(k==='guide'&&!s.modal){s.tip=false;s.guide=true;sync();return}
 if(s.modal){
  if(k==='no'||k==='B'||k==='X')s.modal=false
  if(k==='left'||k==='right')s.yes=!s.yes
  if(k==='yes'||(k==='A'&&s.yes)){DDS.close();return}
  if(k==='A')s.modal=false
  sync();return
 }
 if(k==='B'){
  if(s.tip){DDS.close();return}
  s.tip=true;clearTimeout(tipTimer);tipTimer=setTimeout(()=>{s.tip=false;sync()},2000);sync();return
 }
 s.tip=false
 let old=s.v.join(' ')
 s.pad=['up','down','left','right','A','X','Y'].includes(k)
 if(k==='A'){
  if(s.focus===1||s.focus===2){
   let n=presets.find(x=>x>s.v[s.focus]);s.v[s.focus]=n||0
  }else k=labels[s.focus]
 }
 if(k==='up'||k==='down')s.focus=(s.focus+(k==='up'?-1:1)+labels.length)%labels.length
 if(k==='left'||k==='right'){
  if(s.focus===1||s.focus===2)s.v[s.focus]=Math.max(0,Math.min(115,s.v[s.focus]+(k==='left'?-1:1)))
  else if(s.focus===0)s.v[0]=+(k==='right')
  else s.focus=({3:4,4:3,5:6,6:5})[s.focus]
 }
 if(k==='X'||k==='exit'){s.modal=true;s.yes=true}
 if(k==='Y'||k==='swap')s.swap=!s.swap
 if(k==='master')s.v[0]=1-s.v[0]
 if(k==='language')s.v[3]=1-s.v[3]
 if(k==='reset')s.v=[0,75,75,s.v[3]]
 if(k==='slower'||k==='faster')s.speed=Math.max(0,Math.min(4,s.speed+(k==='slower'?-1:1)))
 if(k==='play')s.run=!s.run
 if(/^v[12]_[0-9]+$/.test(k)){s.focus=+k[1];s.v[s.focus]=+k.slice(3)}
 if(k==='save')apply('save')
 else if(old!==s.v.join(' ')){s.msg=1;apply('set')}
 sync()
}
const canvas=$('chart'),ctx=canvas.getContext('2d',{alpha:false})
let x=.4,dir=1,held=false,prev=0,anim=0
function move(e){
 const r=canvas.getBoundingClientRect()
 x=Math.min(1,Math.max(0,((e.clientX-r.left)/r.width-.12)/.76))
}
canvas.onpointerdown=e=>{held=true;canvas.setPointerCapture(e.pointerId);move(e)}
canvas.onpointermove=e=>{if(held)move(e)}
canvas.onlostpointercapture=()=>held=false
function frame(now){
 if($('test').hidden){anim=0;return}
 const w=Math.round(canvas.clientWidth*devicePixelRatio),h=Math.round(canvas.clientHeight*devicePixelRatio)
 if(w!==canvas.width||h!==canvas.height){canvas.width=w;canvas.height=h}
 if(!held&&s.run){
  x+=dir*Math.min(40,now-prev)*[.5,1,1.5,2,3][s.speed]/1800
  if(x>=1||x<=0){dir*=-1;x=Math.min(1,Math.max(0,x))}
 }
 prev=now
 const pos=Math.round(w*(.76*x+.12)),unit=Math.max(1,Math.floor(w/100))
 for(let i=0;i<3;i++){
  let y=Math.floor(h*i/3),hh=Math.ceil(h/3)
  ctx.fillStyle=['#404040','#c0c0c0','#808080'][i];ctx.fillRect(0,y,w,hh)
  const colors=['#a0a0a0','#505050','#70edc6']
  ctx.fillStyle=colors[i];ctx.fillRect(pos-9*unit,y+hh*.18,9*unit,hh*.64)
  for(let j=0;j<4;j++){
   if(i===2)ctx.fillStyle=['#ef6255','#5bdc77','#537fff','#fff'][j]
   ctx.fillRect(pos+unit*(1+j*2),y+hh*.18,Math.max(2,unit-j*2),hh*.64)
  }
 }
 anim=requestAnimationFrame(frame)
}
DDS.ready()
