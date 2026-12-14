"""Assemble native matching frames, then inspect the decoded H.264 stream."""
import sys,subprocess as sp,json,re,hashlib,os,shutil,tempfile
from pathlib import Path
P=Path(__file__).resolve().parents[1]
ff=sys.argv[1];out=Path(sys.argv[2]).resolve();out.mkdir(exist_ok=True,parents=True)
U,L=[json.loads((P/'Validation'/(name+'.json')).read_text()) for name in ('upper','lower')]
assert U==L and list(map(int,U))==list(range(330))
locked=P/'Validation'/'locked.json'
source=json.loads(locked.read_text()) if locked.is_file() else U
# Hold the complete scene, including dust. All three passes use the identical exposure table.
exposures={f:next((s for s in (18,68,135) if s<=f<=s+2),f) for f in range(330)}
assert all(U[str(exp)]==source[str(f)] for f,exp in exposures.items())
U=source
assert U['0']['visible']==U['329']['visible']==0
for t in (18,68,135):assert U[str(t)]==U[str(t+1)]==U[str(t+2)] and U[str(t+3)]!=U[str(t)]
assert U['0']['projection']==U['329']['projection'] and U['0']['width']==U['329']['width']
assert len({k['width'] for k in U.values()})>35
scratch=tempfile.TemporaryDirectory(dir=P)
work=Path(scratch.name)
for folder in ('upper','lower','grid'):
    frames=sorted((P/folder).glob('*.png'))
    assert len(frames)==330 and all(f.stem==f'{n:03}' for n,f in enumerate(frames))
    (work/folder).mkdir()
    for n,idx in exposures.items():
        dst=work/folder/f'{n:03}.png'
        try:os.link(frames[idx],dst)
        except OSError:shutil.copyfile(frames[idx],dst)
def run(args):
    r=sp.run([ff,'-nostdin','-hide_banner',*map(str,args)],stdout=sp.PIPE,stderr=sp.PIPE)
    if r.returncode: raise RuntimeError(r.stderr.decode('utf8','replace')[-1500:])
    return r.stderr.decode('utf8','replace')
for label,w,h,level,rate,buffer in [('4K',2160,3840,'5.2','150M','180M'),('1080x1920',1080,1920,'4.2','48M','60M')]:
    video=out/f'FrostBloom_{label}.mp4'
    print('ENCODING',video,flush=True)
    dims=f'{w}x{h}'
    convert='scale=in_range=pc:out_range=tv:out_color_matrix=bt709'
    if w==1080:convert+=':w=1080:h=1920:flags=lanczos+accurate_rnd+full_chroma_int'
    graph='[1:v][2:v]overlay=format=rgb:shortest=1[fin];[0:v][fin]vstack=inputs=2,drawbox=x=0:y=1918:w=iw:h=4:color=white@0.72:t=fill,drawtext=fontfile=/Windows/Fonts/seguisb.ttf:text=P R O C E S S:fontsize=76:fontcolor=white@0.94:shadowcolor=black@0.32:shadowy=3:x=88:y=86,drawtext=fontfile=/Windows/Fonts/seguisb.ttf:text=F I N A L:fontsize=76:fontcolor=white@0.94:shadowcolor=black@0.32:shadowy=3:x=88:y=2006,'+convert+',format=yuv420p[v]'
    if '--verify-only' not in sys.argv:
        cmd=['-y','-filter_complex_threads',3]
        for folder in ('upper','grid','lower'):
            cmd+=['-threads',2,'-framerate',60,'-start_number',0,'-i',work/folder/'%03d.png']
        run(cmd+['-filter_complex',graph,'-map','[v]','-an','-c:v','libx264','-threads',5,'-preset','medium',
             '-crf',14,'-profile:v','high','-level:v',level,'-maxrate',rate,'-bufsize',buffer,'-refs',3,'-g',60,
             '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',video])
    info=run(['-xerror','-err_detect','explode','-i',video,'-vf','showinfo','-an','-f','null','-'])
    matches=re.findall(r'\bn:\s*(\d+)\s+pts:\s*(\d+)\s+pts_time:\s*([.\d]+)',info)
    assert len(matches)==330 and all(int(n)==i and abs(float(t)-i/60)<.00001 for i,(n,p,t) in enumerate(matches))
    assert len(set(int(p)-int(matches[i-1][1]) for i,(n,p,t) in enumerate(matches) if i))==1
    hd=info.split('Stream mapping')[0]
    print(hd,flush=True)
    assert all(x in hd for x in ('h264 (High)',dims,'yuv420p','60 fps','00:00:05.50','DAR 9:16')) and 'Audio:' not in hd
    data=video.read_bytes()
    offset=0;atoms=[]
    while offset<len(data):
        n=int.from_bytes(data[offset:offset+4],'big')
        assert n>=8
        atoms.append(data[offset+4:offset+8].decode())
        offset+=n
    assert offset==len(data) and atoms.index('moov')<atoms.index('mdat')
    report=dict(matched_frames=len(U),decoded_frames=len(matches),fps=60,duration_s=5.5,dimensions=[w,h],audio_streams=0,faststart=True,
        atoms=atoms,codec='h264',profile='High',level=level,pixel_format='yuv420p',pts_increment=int(matches[1][1]),holds=[[18,20],[68,70],[135,137]],first_last_visible=[U['0']['visible'],U['329']['visible']],sha256=hashlib.sha256(data).hexdigest())
    (P/'Validation'/f'labeled_{label}.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
scratch.cleanup()
