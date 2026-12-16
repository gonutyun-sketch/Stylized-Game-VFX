"""Write the vote grid, one-cycle previews and the repeated master."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess as sp,sys
base=Path(__file__).resolve().parents[1]
work=base/'renders'
out=base
previews=work/'previews'
previews.mkdir(exist_ok=True)
quick='test' in sys.argv
font=ImageFont.truetype(str(base/'Source'/'fonts'/'Inter_700Bold.ttf'),58)
names=['Rising_Cross','Vital_Pulse','Life_Convergence','Emerald_Spiral']
def encoder(path,res,threads):
 return sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-s',res,'-framerate','60','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-an','-c:v','libx264','-crf','14','-preset','veryfast','-threads',str(threads),'-movflags','+faststart',str(path)],stdin=sp.PIPE)
grid=encoder(work/'grid.mp4','432x768' if quick else '1080x1920',4)
single=[] if quick else [encoder(previews/f'{i+1:02d}_{name}.mp4','540x960',2) for i,name in enumerate(names)]
plate=(work/'plate.rgb').read_bytes()
for f in range(1,241):
 panel=Image.new('RGB',(1080,1920));d=ImageDraw.Draw(panel)
 for i in range(4):
  pixels=(work/f'{i+1}_{f}.rgb').read_bytes() if 31<=f<=190 else plate
  x=i%2*540;y=i//2*960
  if single:single[i].stdin.write(pixels)
  panel.paste(Image.frombytes('RGB',(540,960),pixels),(x,y))
  d.text((x+60,y+117),str(i+1),font=font,anchor='mm',fill='#f7f9fa')
 d.rectangle((539,0,540,1919),fill='#e8eaeb')
 d.rectangle((0,959,1079,960),fill='#e8eaeb')
 if quick:panel=panel.resize((432,768),Image.Resampling.BILINEAR)
 elif f==94:
  panel.save(work/'Still.png')
  panel.resize((540,960),Image.Resampling.LANCZOS).save(out/'Preview.jpg',quality=94,subsampling=0)
 grid.stdin.write(panel.tobytes())
for p in [grid]+single:
 p.stdin.close()
 if p.wait()!=0:raise RuntimeError('encode failed')
if not quick:
 sp.run(['ffmpeg','-v','error','-y','-stream_loop','1','-i',str(work/'grid.mp4'),'-map','0:v','-c','copy','-movflags','+faststart',str(out/'HealingVFX.mp4')],check=True)
