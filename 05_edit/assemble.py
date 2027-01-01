"""Passage | exact conform and mastering. Standalone Python 3 + FFmpeg with libx264.
From the complete extracted directory, run python 05_edit/assemble.py
or set FF to your ffmpeg executable. Writes scratch renders under a new conform/ directory.
Passing --master writes delivery files to 07_output and 08_preview and refuses to overwrite.
"""
import os, subprocess as sp, sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
ff=os.environ.get("FF","ffmpeg")
archive='--master' in sys.argv
final=root/'07_output' if archive else root/'conform'
small=root/'08_preview' if archive else final
final.mkdir(exist_ok=True);small.mkdir(exist_ok=True)
ranges=[(1, 50), (51, 99), (100, 132), (133, 192), (193, 282), (283, 344), (345, 424), (425, 520), (521, 588), (589, 648)]
wav=root/'06_audio'/'PS-Foley.wav'
def call(args):
 sp.run([ff,'-loglevel','error','-nostdin','-hide_banner','-n','-filter_complex_threads','2','-filter_threads','2',*args],check=True)
src=[];nodes=[]
for j,(a,b) in enumerate(ranges):
 folder=root/'04_render'/('SH%02d'%(j+1))
 files=sorted(folder.glob('PS_*.png'))
 assert [f.name for f in files]==['PS_%04d.png'%k for k in range(a,b+1)],folder
 for p in files:
  with p.open('rb') as r:head=r.read(26)
  assert head[:8]==b'\x89PNG\r\n\x1a\n' and head[16:26]==b'\0\0\x07\x80\0\0\x048\x10\x02',p
 src.extend(['-threads','2','-framerate','24','-start_number',str(a),'-i',str(folder/'PS_%04d.png')])
 nodes.append('[%d:v]setpts=PTS-STARTPTS[s%d]'%(j,j))
nodes.append('[s0][s1][s2][s3][s4][s5][s6][s7][s8][s9]concat=n=10:v=1:a=0,fps=24,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[video]')
movie=final/'Passage.mp4'
enc=['-map_metadata','-1','-c:v','libx264','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','24','-threads','3','-movflags','+faststart','-c:a','aac','-ar','48000','-ac','2']
call([*src,'-i',str(wav),'-filter_complex',';'.join(nodes),'-map','[video]','-map','10:a','-t','27','-force_key_frames','2.08333333,4.12500000,5.50000000,8.00000000,11.75000000,14.33333333,17.66666667,21.66666667,24.50000000','-crf','16','-preset','medium','-b:a','192k',*enc,str(movie)])
for j,(a,b) in enumerate(ranges,1):
 low=small/('SH%02d_proxy.mp4'%j)
 call(['-threads','2','-i',str(movie),'-ss','%.9f'%((a-1)/24),'-t','%.9f'%((b-a+1)/24),'-map','0:v','-map','0:a','-vf','scale=960:540:flags=lanczos','-preset','fast','-b:v','1850k','-maxrate','2660k','-bufsize','3720k','-b:a','96k',*enc,str(low)])
print('CONFORMED',movie.name,movie.stat().st_size,'and 10 shot proxies',flush=True)
