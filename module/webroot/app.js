const panel=document.getElementById('openPanel'), statusText=document.getElementById('state')
window.odDone=(code,out,err)=>{
 panel.hidden=false
 statusText.textContent=+code?'启动失败 / Failed · '+(err||out||code):'测试已结束 / Session closed'

}
function start(){
 panel.hidden=true
 window.ksu.exec('sh /data/adb/modules/ddsod/session.sh','{}','odDone')
}
panel.onclick=start
start()
