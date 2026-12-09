import sys
from pathlib import Path
import pymupdf as fitz
from PIL import Image
books={'mp3':'MP3 Bangla [boimate.com]_compressed.pdf','shekor':'শীকর_বাংলা_প্রশ্নপাঠ_compressed.pdf'}
book,page,dest=sys.argv[1],int(sys.argv[2]),sys.argv[3]
rotation=int(sys.argv[4]) if len(sys.argv)>4 else 0
doc=fitz.open(Path('/home/user/uploads')/books[book]);p=doc[page-1]
scale=float(sys.argv[5]) if len(sys.argv)>5 else (2.6 if book=='mp3' else 2.4)
pix=p.get_pixmap(matrix=fitz.Matrix(scale,scale),colorspace=fitz.csGRAY)
img=Image.frombytes('L',(pix.width,pix.height),pix.samples)
# Rotation is only an OCR aid: scanner pages can be sideways inside a portrait PDF.
# The caller records which orientation produced the text; it is not a verification claim.
if rotation:img=img.rotate(-rotation,expand=True)
img.save(dest)
