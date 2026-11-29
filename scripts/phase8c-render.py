"""Decode actual generated SVG/PDF fixtures; optional Python dependencies. No browser claim."""
import sys,json,re
from pathlib import Path
import cairosvg,cv2,numpy as np,fitz
root=Path(sys.argv[1]); detector=cv2.QRCodeDetector()
for svg in sorted(root.glob('qr-*.svg')):
    expected=svg.with_suffix('.txt').read_text()
    png=cairosvg.svg2png(url=str(svg),output_width=720,output_height=720)
    im=cv2.imdecode(np.frombuffer(png,np.uint8),cv2.IMREAD_GRAYSCALE)
    decoded,_,_=detector.detectAndDecode(im)
    assert decoded==expected,(svg,decoded,expected)
    print(f'{svg.name}: decoded exact resource URL')
meta=json.loads((root/'expected.json').read_text());pdf=fitz.open(root/'individual.pdf');norm=lambda s:re.sub(r'\s+','',s)
text=' '.join(p.get_text() for p in pdf)
for field,*_ in meta['entries'][0]['fields']:assert norm(field) in norm(text),field
expected=meta['entries'][0]['url'];found=[]
for page in pdf:
    pix=page.get_pixmap(matrix=fitz.Matrix(4,4),clip=fitz.Rect(480,0,585,792));im=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,pix.n)
    value,_,_=detector.detectAndDecode(cv2.cvtColor(im,cv2.COLOR_RGB2GRAY))
    if value:found.append(value)
assert found==[expected],found
print(f'individual.pdf: {len(pdf)} rendered page(s), source fields intact, exact card QR decoded')
