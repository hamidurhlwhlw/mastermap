const {createWorker}=require('tesseract.js');
const fs=require('fs');
(async()=>{
 let w;try{w=await createWorker('osd',1,{cachePath:__dirname});}catch(e){console.log('osd worker fail',String(e));return}
 for(const n of [8,69,104,108,130,212,2,300]){
  try{const r=await w.detect(`${__dirname}/audit-${n}.png`);console.log(n,JSON.stringify(r.data));}catch(e){console.log(n,'ERR',String(e).slice(0,120))}
 }
 await w.terminate();
})().catch(e=>console.error('FATAL',e));
