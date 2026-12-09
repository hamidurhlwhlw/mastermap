"""Detect likely sideways scanned content; does not imply transcription verification."""
import json,sys
from pathlib import Path
import pymupdf as fitz
import numpy as np
p=Path('/home/user/uploads/শীকর_বাংলা_প্রশ্নপাঠ_compressed.pdf');doc=fitz.open(p);rows=[]
for n in range(len(doc)):
 pix=doc[n].get_pixmap(matrix=fitz.Matrix(.8,.8),colorspace=fitz.csGRAY);im=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width)
 dark=(im<150); profiles=dark[:,int(im.shape[1]*.1):int(im.shape[1]*.9)].mean(axis=1);k=int(len(profiles)*.2)
 top=float(np.mean(profiles[:k]<.01));bottom=float(np.mean(profiles[-k:]<.01));blank=float(np.mean(profiles<.01))
 sideways=top>.9 and bottom>.85 and blank>.38
 rows.append({'pdf_page':n+1,'sideways_candidate':sideways,'blank_top_fraction':round(top,3),'blank_bottom_fraction':round(bottom,3),'blank_row_fraction':round(blank,3),'method':'dark-pixel blank edge heuristic; requires visual check'})
Path('/home/user/research/ocr/shekor-orientation-audit.json').write_text(json.dumps(rows,indent=2)); print('pages',len(rows),'sideways candidates',sum(r['sideways_candidate'] for r in rows));print('sample page candidates',[r['pdf_page'] for r in rows if r['sideways_candidate']][:25])
