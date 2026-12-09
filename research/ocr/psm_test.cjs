const {createWorker}=require('tesseract.js');
(async()=>{
 const w=await createWorker('ben',1,{cachePath:__dirname});
 for(const psm of ['3','4','6']){
  await w.setParameters({tessedit_pageseg_mode:psm,user_defined_dpi:'300',preserve_interword_spaces:'1'});
  const r=await w.recognize('/tmp/enh_2_raw.png');
  console.log('psm',psm,'conf',r.data.confidence,'bn',(r.data.text.match(/[\u0980-\u09ff]/g)||[]).length);
  if(psm==='4')console.log(r.data.text.slice(0,400));
 }
 await w.terminate();
})();
