"""Use the same upper and lower native passes as the movie, on approved frame 106."""
from pathlib import Path
import subprocess,sys
P=Path(__file__).resolve().parents[1]
out=Path(sys.argv[2]).resolve()
out.mkdir(exist_ok=True,parents=True)
args=[sys.argv[1],'-nostdin','-loglevel','error','-y']
for folder in ['upper','grid','lower']:
    args.extend(['-i',P/folder/'106.png'])
subprocess.run(args+['-filter_complex','[1:v][2:v]overlay=format=rgb:shortest=1[fin];[0:v][fin]vstack=inputs=2,drawbox=x=0:y=1918:w=iw:h=4:color=white@0.72:t=fill,drawtext=fontfile=/Windows/Fonts/seguisb.ttf:text=P R O C E S S:fontsize=76:fontcolor=white@0.94:shadowcolor=black@0.32:shadowy=3:x=88:y=86,drawtext=fontfile=/Windows/Fonts/seguisb.ttf:text=F I N A L:fontsize=76:fontcolor=white@0.94:shadowcolor=black@0.32:shadowy=3:x=88:y=2006,format=rgb24[v]','-map','[v]','-frames:v','1','-update','1',out/'FrostBloom_ARTWORK.png'],check=True)
