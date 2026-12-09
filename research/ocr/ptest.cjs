const {createWorker}=require('tesseract.js');const {execFileSync}=require('child_process');const fs=require('fs');
(async()=>{
 const w=await createWorker('ben',1,{cachePath:__dirname});
 for(const scale of [2.4,3.2]){
  execFileSync('python3',['-c',`import pymupdf;from PIL import Image
d=pymupdf.open('/home/user/uploads/শীকর_বাংলা_প্রশ্নপাঠ_compressed.pdf');p=d[1].get_pixmap(matrix=pymupdf.Matrix(${scale},${scale}),colorspace=pymupdf.csGRAY);open('/tmp/p2_${scale}.png','wb').write(p.tobytes('png'))`]);
  const r=await w.recognize(`/tmp/p2_${scale}.png`);
  console.log('scale',scale,'conf',r.data.confidence,'bn',(r.data.text.match(/[\u0980-\u09ff]/g)||[]).length);
  console.log(r.data.text.slice(0,700));
 }
 await w.terminate();
})();
