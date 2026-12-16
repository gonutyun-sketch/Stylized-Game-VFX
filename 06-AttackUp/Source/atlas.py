"""Convert isolated light passes to 8 by 8 straight-alpha flipbooks."""
import numpy as np
from PIL import Image
from pathlib import Path
base=Path(__file__).resolve().parents[1]
folder=base/'Flipbooks'
folder.mkdir(exist_ok=True)
work=base/'renders'
for i,name in enumerate(['PowerRise','Overdrive','Surge','TwinRush'],1):
 atlas=Image.new('RGBA',(2048,2048))
 for n in range(64):
  f=round(31+n*159/63)
  src=Image.frombytes('RGB',(540,960),(work/f'fx_{i}_{f}.rgb').read_bytes())
  square=Image.new('RGB',(960,960))
  square.paste(src,(210,0))
  pixels=np.array(square.resize((256,256),Image.Resampling.LANCZOS),dtype=np.float32)
  y,x=np.ogrid[:256,:256]
  margin=np.minimum(np.minimum(y,255-y),np.minimum(x-56,199-x))
  pixels*=np.clip((margin-1)/6,0,1)[:,:,None]
  alpha=pixels.max(axis=2)
  alpha[alpha<4]=0
  rgb=np.clip(np.round(pixels*255/np.maximum(alpha[:,:,None],1)),0,255)
  rgb[alpha==0]=0
  rgba=np.dstack((rgb,alpha)).astype(np.uint8)
  if n in (0,63):rgba[:]=0
  atlas.paste(Image.fromarray(rgba),(n%8*256,n//8*256))
 atlas.save(folder/(name+'.png'),compress_level=7)
