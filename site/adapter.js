/* Broke Bois Secret Santa: Firestore adapter, no sign-in.
   Each boi picks his name and a secret code. The code never leaves the phone:
   it derives a key that encrypts his private details before they're stored,
   and the same code unlocks them on any other device. */
(()=>{
const cfg=window.BB_CONFIG||{},fbc=cfg.firebase||{};
const BOIS=cfg.bois||["Aisu","Basu","Harshit","Samanyu","Tushar"];
const OWNER=cfg.ownerName||"Aisu";
if(!window.firebase||!fbc.apiKey||/PASTE/i.test(fbc.apiKey)){window.__bbSetupMissing=true;window.claude={use:async()=>null};return;}
firebase.initializeApp(fbc);
const fs=firebase.firestore();
const sub=crypto.subtle,te=new TextEncoder(),td=new TextDecoder();
const b64=buf=>{const a=new Uint8Array(buf);let s="";for(let i=0;i<a.length;i+=8192)s+=String.fromCharCode.apply(null,a.subarray(i,i+8192));return btoa(s)};
const unb64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
const idOf=n=>"boi-"+n;
const SKEY="bb-santa-26-session";

/* ---- encryption of the private folder ---- */
let K=null,ME=null;
async function deriveKey(name,code){
  const base=await sub.importKey("raw",te.encode(code),"PBKDF2",false,["deriveKey"]);
  return sub.deriveKey({name:"PBKDF2",salt:te.encode("bb-santa-26|"+name),iterations:310000,hash:"SHA-256"},base,{name:"AES-GCM",length:256},true,["encrypt","decrypt"]);
}
async function enc(obj){const iv=crypto.getRandomValues(new Uint8Array(12));return {v:1,iv:b64(iv),ct:b64(await sub.encrypt({name:"AES-GCM",iv},K,te.encode(JSON.stringify(obj))))}}
async function dec(box){return JSON.parse(td.decode(await sub.decrypt({name:"AES-GCM",iv:unb64(box.iv)},K,unb64(box.ct))))}
const isPriv=p=>/^data\/users\/[^/]+\/[^/]+$/.test(p);

/* ---- db interface ---- */
const codes={"permission-denied":"invalid_argument","invalid-argument":"invalid_argument","failed-precondition":"invalid_argument","not-found":"invalid_argument","resource-exhausted":"resource_exhausted","unavailable":"unavailable","deadline-exceeded":"unavailable"};
const mapErr=e=>e&&e.code&&!codes[e.code]&&/_/.test(e.code)?e:{code:codes[e&&e.code]||"unavailable",message:(e&&e.message)||String(e)};
const guard=p=>Promise.resolve(p).catch(e=>{throw mapErr(e)});
const meta=m=>({fromCache:!!(m&&m.fromCache),hasPendingWrites:!!(m&&m.hasPendingWrites)});
const wrapSnap=(s,data)=>({id:s.id,exists:!!s.exists,data:()=>s.exists?(data!==undefined?data:s.data()):undefined,metadata:meta(s.metadata)});
const wrapQ=q=>({docs:q.docs.map(d=>wrapSnap(d)),size:q.size,empty:q.empty,metadata:meta(q.metadata),docChanges:()=>[]});
function docRef(path){
  if(path.split("/").length%2)throw new TypeError("Document paths need an even number of segments: "+path);
  const r=fs.doc(path),priv=isPriv(path);
  return {id:r.id,path,
    get:()=>guard(r.get().then(async s=>{
      if(!priv||!s.exists)return wrapSnap(s);
      try{return wrapSnap(s,await dec(s.data()))}catch(e){throw {code:"unavailable",message:"Couldn't unlock your private details."}}
    })),
    set:d=>guard(priv?enc(d).then(x=>r.set(x)):r.set(d)),
    update:d=>guard(r.update(d)),
    delete:()=>guard(r.delete()),
    onSnapshot:(next,err)=>r.onSnapshot(s=>next(wrapSnap(s)),e=>err&&err(mapErr(e))),
    collection:c=>colRef(path+"/"+c),
    acquire:({holder,ttlMs=30000})=>guard(fs.runTransaction(async t=>{
      const s=await t.get(r),d=s.exists?s.data():null,now=Date.now();
      if(d&&d.h&&d.h!==holder&&d.exp>now)return {acquired:false};
      t.set(r,{h:holder,exp:now+Math.min(600000,Math.max(1000,ttlMs))});
      return {acquired:true};
    }))};
}
function colRef(path){
  if(path.split("/").length%2===0)throw new TypeError("Collection paths need an odd number of segments: "+path);
  const c=fs.collection(path);
  return {path,
    doc:id=>docRef(path+"/"+(id||c.doc().id)),
    get:()=>guard(c.get()).then(wrapQ),
    onSnapshot:(next,err)=>c.onSnapshot(q=>next(wrapQ(q)),e=>err&&err(mapErr(e)))};
}
const db=Object.freeze({doc:docRef,collection:colRef});

/* ---- "who are you" screen ---- */
let resolveReady;const ready=new Promise(r=>resolveReady=r);
const css=`.si{position:fixed;inset:0;z-index:70;background:rgba(8,7,6,.9);display:grid;place-items:center;padding:18px;overflow:auto}
.si .box{background:#211e1b;border:1px solid #35312c;border-radius:22px;padding:26px;max-width:440px;width:100%;color:#efe8dc;font-family:Archivo,system-ui,sans-serif}
.si .hi{font-family:'Yatra One',sans-serif;color:#ff3b2a;font-size:18px;display:block;margin-bottom:4px}
.si h3{font-family:Anton,Impact,sans-serif;font-weight:400;font-size:34px;line-height:1.05;margin:0 0 8px;text-transform:uppercase}
.si p{color:#a59d91;margin:0 0 16px;font-size:15px;line-height:1.5}
.si .ch{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:16px}
.si .ch button{min-height:44px;padding:8px 16px;border-radius:999px;border:1.5px solid #35312c;background:#0a0908;color:#efe8dc;font:600 15px Archivo,system-ui,sans-serif;cursor:pointer}
.si .ch button[aria-pressed=true]{background:#ff3b2a;border-color:#ff3b2a;color:#fff}
.si label{display:grid;gap:6px;font-size:14px;font-weight:600;margin-bottom:12px}
.si input{min-height:48px;border-radius:12px;border:1.5px solid #35312c;background:#0a0908;color:#efe8dc;font:16px Archivo,system-ui,sans-serif;padding:10px 14px;width:100%;box-sizing:border-box}
.si input:focus{outline:none;border-color:#ff3b2a}
.si .go{min-height:48px;width:100%;border-radius:999px;border:0;background:#ff3b2a;color:#fff;font:800 16px Archivo,system-ui,sans-serif;cursor:pointer;margin-top:4px}
.si .go[disabled]{opacity:.45;cursor:not-allowed}
.si .err{color:#ff6b5d;font-weight:700;font-size:14px;margin-top:12px;min-height:1em}
.si .nt{font-size:13px;color:#a59d91;margin-top:12px}
.who{font-size:13px;color:#a59d91}.who button{background:none;border:0;color:inherit;text-decoration:underline;cursor:pointer;font:inherit;padding:4px}`;
const st=document.createElement("style");st.textContent=css;document.head.appendChild(st);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function showGate(){
  const box=document.createElement("div");box.className="si";box.setAttribute("role","dialog");box.setAttribute("aria-modal","true");
  box.innerHTML=`<div class="box"><span class="hi">कौन है बे?</span><h3>Which boi are you?</h3><p>Tap your name. First time, you set a secret code. Use the same code on any other phone.</p>
  <div class="ch" id="siNames">${BOIS.map(n=>`<button type="button" data-n="${esc(n)}" aria-pressed="false">${esc(n)}</button>`).join("")}</div>
  <form id="siForm" class="hidden" novalidate>
    <label><span id="siLbl">Secret code</span><input id="siCode" type="password" autocomplete="off" minlength="6" maxlength="64" placeholder="6+ letters or numbers"></label>
    <label id="siConfWrap" style="display:none">Type it again<input id="siConf" type="password" autocomplete="off" maxlength="64"></label>
    <button class="go" id="siGo" type="submit" disabled>Enter the booth</button>
    <div class="err" id="siErr" role="alert"></div>
    <div class="nt" id="siNote"></div>
  </form></div>`;
  document.body.appendChild(box);
  const $=id=>box.querySelector("#"+id);
  let name=null,isNew=false,busy=false;
  $("siForm").style.display="none";
  $("siNames").addEventListener("click",async e=>{
    const b=e.target.closest("[data-n]");if(!b||busy)return;
    name=b.dataset.n;for(const x of $("siNames").children)x.setAttribute("aria-pressed",String(x===b));
    $("siErr").textContent="";$("siGo").disabled=true;$("siForm").style.display="block";$("siNote").textContent="Checking…";
    try{const s=await fs.doc(`data/users/${idOf(name)}/auth`).get();if(name!==b.dataset.n)return;isNew=!s.exists}catch(err){$("siNote").textContent="";$("siErr").textContent="Can't reach the booth. Check your internet and try again.";return}
    $("siLbl").textContent=isNew?`Set a secret code for ${name}`:`${name}'s secret code`;
    $("siConfWrap").style.display=isNew?"grid":"none";
    $("siNote").textContent=isNew?"Don't share it. Forget it and Aisu has to reset your spot.":"Forgot it? Ask Aisu to reset your spot.";
    $("siGo").disabled=false;$("siCode").value="";$("siConf").value="";$("siCode").focus();
  });
  $("siForm").addEventListener("submit",async e=>{
    e.preventDefault();if(!name||busy)return;
    const code=$("siCode").value,err=$("siErr");err.textContent="";
    if(code.length<6)return err.textContent="Code needs at least 6 characters.";
    if(isNew&&code!==$("siConf").value)return err.textContent="The two codes don't match.";
    busy=true;$("siGo").disabled=true;$("siGo").textContent="Unlocking…";
    try{
      const k=await deriveKey(name,code),ref=fs.doc(`data/users/${idOf(name)}/auth`);
      K=k;
      if(isNew){
        const s=await ref.get();
        if(s.exists){err.textContent=`Someone just set up ${name}. If that wasn't you, tell Aisu.`;K=null;return}
        await ref.set(await enc({ok:"bb",name}));
      }else{
        const s=await ref.get();
        if(!s.exists){err.textContent="That spot was just reset. Tap your name again.";K=null;return}
        try{const c=await dec(s.data());if(c.ok!=="bb")throw 0}catch(x){K=null;err.textContent="Wrong code. Try again.";return}
      }
      try{localStorage.setItem(SKEY,JSON.stringify({name,k:b64(await sub.exportKey("raw",K))}))}catch(x){}
      box.remove();enter(name);
    }catch(x){K=null;err.textContent="Couldn't unlock. Check your internet and try again."}
    finally{busy=false;$("siGo").disabled=false;$("siGo").textContent="Enter the booth"}
  });
}
function whoLine(){
  const f=document.querySelector("footer .wrap");if(!f)return;
  const w=document.createElement("span");w.className="who";w.textContent=`You're ${ME} on this phone · `;
  const b=document.createElement("button");b.type="button";b.textContent="Switch boi";
  b.onclick=()=>{try{localStorage.removeItem(SKEY)}catch(x){}location.reload()};w.appendChild(b);f.appendChild(w);
}
function enter(name){ME=name;window.__BB_NAME=name;resolveReady();if(document.readyState==="loading")addEventListener("DOMContentLoaded",whoLine);else whoLine()}
(async()=>{
  let s=null;try{s=JSON.parse(localStorage.getItem(SKEY)||"null")}catch(e){}
  if(s&&s.name&&s.k&&BOIS.includes(s.name)){
    try{
      K=await sub.importKey("raw",unb64(s.k),{name:"AES-GCM"},true,["encrypt","decrypt"]);
      const a=await fs.doc(`data/users/${idOf(s.name)}/auth`).get();
      if(a.exists){const c=await dec(a.data());if(c.ok==="bb")return enter(s.name)}
    }catch(e){if(e&&e.code==="unavailable")return enter(s.name)}
    K=null;try{localStorage.removeItem(SKEY)}catch(e){}
  }
  if(document.body)showGate();else addEventListener("DOMContentLoaded",showGate);
})();

const user=Object.freeze({
  id:async()=>{await ready;return idOf(ME)},
  isOwner:async()=>{await ready;return ME===OWNER},
  canEdit:async()=>true,
  can:async()=>true
});
window.claude={use:async n=>{await ready;return n==="db"?db:n==="user"?user:null}};
})();
