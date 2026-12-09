// Resumable, unverified first-pass OCR for both scanned books.
// Pages whose earlier output was produced with a rough rotation heuristic are re-done with
// a text-yield comparison between upright and sideways renders. Nothing here is a
// transcript verification, translation, answer check or exam-appearance check.
const {createWorker}=require('tesseract.js');
const fs=require('fs'),cp=require('child_process');
// Higher render scale measurably reduced character loss on these low-quality scans.
const SCALE={shekor:2.0,mp3:2.0};
const ROOT='/home/user/book-transcription';
const books=[{id:'shekor',pages:420},{id:'mp3',pages:543}];
const SUSPECT='autoRotated90';// old schema marker for heuristic rotation
const tasks=[];
const perBook={};
for(const b of books){
 fs.mkdirSync(`${ROOT}/${b.id}`,{recursive:true});
 for(let p=1;p<=b.pages;p++){
  const dest=`${ROOT}/${b.id}/${String(p).padStart(4,'0')}.json`;let redo=!fs.existsSync(dest),old=null;
  if(!redo){try{old=JSON.parse(fs.readFileSync(dest,'utf8'));if(old[SUSPECT]===true||!old.orientationDecision||!(old.renderScale>=1.9))redo=true;}catch(e){redo=true;}}
  if(redo){(perBook[b.id]=perBook[b.id]||[]).push({book:b.id,page:p,old});}
 }
}
// Interleave the two books so progress is visible in both instead of finishing one first.
for(let i=0;i<Math.max(perBook.shekor?.length||0,perBook.mp3?.length||0);i++){
 for(const id of ['shekor','mp3'])if(perBook[id]&&perBook[id][i])tasks.push(perBook[id][i]);
}
const bn=s=>(s.match(/[\u0980-\u09FF]/g)||[]).length;
const confWeighted=d=>{let n=0;if(Array.isArray(d.words))for(const w of d.words)if(w.confidence>60)n+=(w.text.match(/[\u0980-\u09FF]/g)||[]).length;return n;};
let next=0,completed=0,failed=0,redone=0;
function snapshot(running=true){const counts={};for(const b of books)counts[b.id]=fs.readdirSync(`${ROOT}/${b.id}`).filter(x=>/^\d{4}\.json$/.test(x)).length;
 const status={totalPages:963,queuedThisRun:tasks.length,completedThisRun:completed,failedThisRun:failed,remainingThisRun:Math.max(0,tasks.length-completed-failed),reprocessedOrientationPages:redone,pagesWithOcr:counts.shekor+counts.mp3,pagesWithOcrByBook:counts,running,verification:'OCR FIRST PASS ONLY — NOT HUMAN VERIFIED',updatedAt:new Date().toISOString()};
 fs.writeFileSync(`${ROOT}/progress.json.tmp`,JSON.stringify(status,null,2));fs.renameSync(`${ROOT}/progress.json.tmp`,`${ROOT}/progress.json`);}
async function run(index){
 const worker=await createWorker('ben+eng',1,{cachePath:__dirname});
 await worker.setParameters({preserve_interword_spaces:'1'});
 while(next<tasks.length){
  const t=tasks[next++],dest=`${ROOT}/${t.book}/${String(t.page).padStart(4,'0')}.json`,img=`${ROOT}/working-${index}-`;
  try{
   const attempt=async(rot)=>{
    let lastErr=null;
    for(let k=0;k<2;k++){
     try{
      cp.execFileSync('python3',[`${__dirname}/render_page.py`,t.book,String(t.page),img+'x.png',String(rot),String(SCALE[t.book])],{timeout:120000});
      const {data}=await worker.recognize(img+'x.png');
      return {rotation:rot,text:data.text,confidence:data.confidence,bnChars:bn(data.text),weighted:confWeighted(data)};
     }catch(e){lastErr=e;await new Promise(r=>setTimeout(r,1500));}
    }
    throw lastErr||new Error('render/ocr failed');
   };
   let best=await attempt(0);const tried=[{rotation:0,bnChars:best.bnChars,confidence:best.confidence}];
   // Weak Bengali yield can mean a sideways scan OR a divider/blank page; test other orientations.
   // Only pay for extra orientation passes on pages that yielded very little Bengali text.
   if(best.bnChars<700){
    const a90=await attempt(90);tried.push({rotation:90,bnChars:a90.bnChars,confidence:a90.confidence});
    if(a90.bnChars>best.bnChars)best=a90;
    if(best.bnChars<700){
     const a270=await attempt(270);tried.push({rotation:270,bnChars:a270.bnChars,confidence:a270.confidence});
     if(a270.bnChars>best.bnChars)best=a270;
    }
   }
   const decision=best.rotation===0?'upright':best.rotation===90?'upright-after-90-degree-test':best.rotation===270?'upright-after-270-degree-test':'upright';
   const record={bookId:t.book,pdfPage:t.page,text:best.text,engineConfidence:best.confidence,orientationDecision:best.rotation===0?'upright':'rotated-'+best.rotation,orientationComparison:tried,lowYieldPossibleBlankOrDivider:best.weighted<80,reviewStatus:'ocr-unverified',questionStructureVerified:false,examReferencesVerified:false,renderScale:SCALE[t.book],method:'tesseract.js 7 ben+eng LSTM, grayscale whole-page render at higher scale, orientation chosen by confident Bengali text yield',completedAt:new Date().toISOString()};
   if(t.old){const keep=`${ROOT}/superseded/${t.book}`;fs.mkdirSync(keep,{recursive:true});const k=`${keep}/${String(t.page).padStart(4,'0')}.json`;if(!fs.existsSync(k))fs.writeFileSync(k,JSON.stringify(t.old,null,2));redone++;}
   fs.writeFileSync(dest+'.tmp',JSON.stringify(record,null,2));fs.renameSync(dest+'.tmp',dest);completed++;
   if(completed%10===0){console.log('page',t.book,t.page,'done',completed,'of',tasks.length,'conf',best.confidence,'rotation',best.rotation,'bnChars',best.bnChars);snapshot();}
  }catch(e){failed++;fs.appendFileSync(`${ROOT}/errors.jsonl`,JSON.stringify({...t,old:undefined,error:String(e)})+'\n');console.error('FAILED',t.book,t.page,String(e));}
  finally{for(const s of ['x.png'])try{fs.unlinkSync(img+s)}catch(e){}}
 }
 await worker.terminate();
}
process.on('uncaughtException',e=>{console.error('UNCAUGHT',String(e));});
process.on('unhandledRejection',e=>{console.error('UNHANDLED',String(e));});
(async()=>{snapshot();await Promise.all([run(0),run(1)]);snapshot(false);console.log('DONE',fs.readFileSync(`${ROOT}/progress.json`,'utf8'));})().catch(e=>{console.error(e);process.exit(1)});
