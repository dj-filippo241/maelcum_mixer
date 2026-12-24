// Prova della pagina in Chrome muto: muove le 22 manopole e le 5 levette. Uso: aprire Chrome --headless=new --mute-audio --autoplay-policy=no-user-gesture-required --remote-debugging-port=9377
// --user-data-dir=<cartella NUOVA> about:blank, poi: node preamp/prova/prova-chrome.mjs <cartella per le immagini> <indirizzo>. Con un profilo usato le manopole restano a fine corsa.
import {readFileSync,writeFileSync} from "node:fs";
const S=process.argv[2],url=process.argv[3];let t;for(let i=0;i<40&&!t;i++){try{t=(await(await fetch("http://127.0.0.1:9377/json")).json()).find(x=>x.type==="page")}catch{}await new Promise(r=>setTimeout(r,250))}
const ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let n=0;const w={},err=[];
ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id)w[m.id]?.(m.result??m);else if(m.method==="Runtime.exceptionThrown")err.push(m.params.exceptionDetails.exception?.description??m.params.exceptionDetails.text)};
const c=(method,params={})=>new Promise(r=>{w[++n]=r;ws.send(JSON.stringify({id:n,method,params}))}),att=ms=>new Promise(r=>setTimeout(r,ms));
const v=async e=>(await c("Runtime.evaluate",{expression:e,returnByValue:true,awaitPromise:true})).result?.value;
const foto=async(f,w_,h,m=false)=>{await c("Emulation.setDeviceMetricsOverride",{width:w_,height:h,deviceScaleFactor:1,mobile:m});await att(300);const r=await c("Page.captureScreenshot",{format:"png",captureBeyondViewport:false});writeFileSync(S+"/"+f,Buffer.from(r.data,"base64"))};
await c("Runtime.enable");await c("Page.enable");await c("Emulation.setDeviceMetricsOverride",{width:1440,height:900,deviceScaleFactor:1,mobile:false});await c("Page.navigate",{url});await att(1200);
const pos=id=>v(`(()=>{const r=document.querySelector("#pannello [id='${id}'] circle:nth-of-type(1)").getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2,r.height]})()`);
const M=(type,x,y,b=1)=>c("Input.dispatchMouseEvent",{type,x,y,button:"left",buttons:b,clickCount:1});
const val=id=>v(`document.getElementById("pannello").querySelector("[id='${id}']").getAttribute("aria-valuetext")`);
const ids=["INGRESSO","GROWL","NASTRO","TAGLIO_SUB_KICK","TAGLIO_KICK_MID","TAGLIO_MID_HIGH","TAGLIO_HIGH_SUPER",...["SUB","KICK","MID","HIGH","SUPER"].flatMap(b=>["GAIN_"+b,"POSITION_"+b,"WIDTH_"+b])];
await v(`document.getElementById("play").click()`);await att(2500);
console.log("suona:",JSON.stringify(await v("window.misure")));
await foto("pg0.png",1440,900);
await v(`document.getElementById("pannello").scrollIntoView({block:"center"})`);
let mossi=0;for(const id of ids){const a=await val(id),[x,y]=await pos(id);await M("mousePressed",x,y);await M("mouseMoved",x,y-30);await M("mouseReleased",x,y-30,0);const b=await val(id);if(a!==b)mossi++;else console.log("fermo",id,a)}
console.log("manopole mosse",mossi,"di",ids.length);
{const m=await v(`(async()=>{const q=document.getElementById("pannello"),k=q.getScreenCTM().inverse();return [...q.querySelectorAll("#COMANDI>[id]")].map(e=>{const r=(e.tagName==="circle"?e:e.querySelector("circle")).getBoundingClientRect(),p=new DOMPoint(r.x+r.width/2,r.y+r.height/2).matrixTransform(k);return [e.id,p.x,p.y]})})()`);
const s=readFileSync(new URL("../pannello/pannello.svg",import.meta.url),"utf8"),F=Object.fromEntries([...s.matchAll(/id="foro_(\w+)" cx="([\d.]+)" cy="([\d.]+)"/g)].map(x=>[x[1],[+x[2],+x[3]]]));
console.log("posizioni a schermo contro i fori:",m.length,"comandi, scarto massimo",Math.max(...m.map(([i,x,y])=>F[i]?Math.hypot(x-F[i][0],y-F[i][1]):999)).toFixed(3),"mm")}
const pr=b=>v(`document.querySelector("[id='KILL_${b}']").getAttribute("aria-pressed")`);
for(const b of["SUB","KICK","MID","HIGH","SUPER"]){const[x,y]=await pos("KILL_"+b),r=[];await M("mousePressed",x,y-5);await M("mouseReleased",x,y-5,0);r.push(await pr(b));await M("mousePressed",x,y-5);await M("mouseReleased",x,y-5,0);r.push(await pr(b));await M("mousePressed",x,y+5);r.push(await pr(b));await M("mouseReleased",x,y+5,0);r.push(await pr(b));console.log("levetta",b,r.join(" "))}
{const[x,y]=await pos("KILL_KICK");await M("mousePressed",x,y-5);await M("mouseReleased",x,y-5,0)}
await att(500);await foto("pg1.png",1440,1300);
console.log("LED",await v(`[...document.querySelectorAll("[id^=LED_],[id^=METER_]")].map(e=>e.getAttribute("fill")).join(" ")`));
await foto("pg2.png",390,800,true);console.log("larghezza telefono",await v("document.documentElement.scrollWidth"));
console.log("errori",err.length,err[0]??"");await c("Browser.close");process.exit(0);
