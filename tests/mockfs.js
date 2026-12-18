(()=>{
const call=async(path,method="GET",body)=>{const r=await fetch(path,{method,headers:{"Content-Type":"application/json"},body:body===undefined?undefined:JSON.stringify(body)});const j=await r.json();if(!r.ok){const e=new Error(j.err);e.code=j.err;throw e}return j};
const md={fromCache:false,hasPendingWrites:false};
const snap=(id,v)=>({id,exists:v!==null&&v!==undefined,data:()=>v==null?undefined:JSON.parse(JSON.stringify(v)),metadata:md});
const E=encodeURIComponent;
const undef=o=>o&&typeof o==="object"&&Object.values(o).some(v=>v===undefined||undef(v));
function doc(p){const id=p.split("/").pop();return {id,__p:p,
 async get(){return snap(id,(await call("/api/doc?p="+E(p))).v)},
 async set(d){if(undef(d)){const e=new Error("undefined field");e.code="invalid-argument";throw e}await call("/api/set?p="+E(p),"POST",d)},
 async update(d){await call("/api/update?p="+E(p),"POST",d)},
 async delete(){await call("/api/del?p="+E(p),"POST",{})},
 onSnapshot(n,er){let last,dead=false;const f=async()=>{if(dead)return;try{const v=(await call("/api/doc?p="+E(p))).v,j=JSON.stringify(v??null);if(j!==last){last=j;n(snap(id,v))}}catch(e){}};f();const i=setInterval(f,250);return ()=>{dead=true;clearInterval(i)}}}}
function col(p){const q=async()=>{const r=await call("/api/list?p="+E(p));const docs=r.docs.map(([id,v])=>snap(id,v));return {docs,size:docs.length,empty:!docs.length,metadata:md}};
 return {doc:id=>doc(p+"/"+(id||Math.random().toString(36).slice(2))),get:q,
 onSnapshot(n){let last,dead=false;const f=async()=>{if(dead)return;try{const s=await q(),j=JSON.stringify(s.docs.map(d=>[d.id,d.data()]));if(j!==last){last=j;n(s)}}catch(e){}};f();const i=setInterval(f,250);return ()=>{dead=true;clearInterval(i)}}}}
const fs={doc,collection:col,runTransaction:async fn=>{let w=null;const res=await fn({get:r=>r.get(),set:(r,d)=>{w=[r.__p,d]}});if(w){const c=await call("/api/cas?p="+E(w[0]),"POST",w[1]);if(!c.ok)return {acquired:false}}return res}};
window.firebase={initializeApp(){},firestore:()=>fs};
})();
