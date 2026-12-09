const {createWorker}=require('tesseract.js');const {execFileSync}=require('child_process');
const py=(code)=>execFileSync('python3',['-c',code]);
(async()=>{
 const w=await createWorker('ben',1,{cachePath:__dirname});
 for(const pg of [2,104]){
  for(const mode of ['raw','clean']){
   py(`import pymupdf,cv2,numpy as np
d=pymupdf.open('/home/user/uploads/শীকর_বাংলা_প্রশ্নপাঠ_compressed.pdf')
p=d[${pg-1}].get_pixmap(matrix=pymupdf.Matrix(2.0,2.0),colorspace=pymupdf.csGRAY)
im=np.frombuffer(p.samples,np.uint8).reshape(p.height,p.width)
if ${pg}==104: im=cv2.rotate(im,cv2.ROTATE_90_COUNTERCLOCKWISE)
if '${mode}'=='clean':
  im=cv2.fastNlMeansDenoising(im,None,7,7,21)
  im=cv2.adaptiveThreshold(im,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,cv2.THRESH_BINARY,41,15)
cv2.imwrite('/tmp/enh_${pg}_${mode}.png',im)`);
   const r=await w.recognize(`/tmp/enh_${pg}_${mode}.png`);
   console.log(pg,mode,'conf',r.data.confidence,'bn',(r.data.text.match(/[\u0980-\u09ff]/g)||[]).length);
   if(mode==='clean')console.log(r.data.text.slice(0,450));
  }
 }
 await w.terminate();
})();
