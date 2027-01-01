"""Render one or all shots to a new folder. No changes to the .blend or supplied frames.
python 05_edit/render_shots.py --blender /path/to/blender --shot 3
"""
from pathlib import Path
import argparse,subprocess
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('--blender',default='blender')
cli.add_argument('--shot',type=int,choices=range(1,11))
cli.add_argument('--out',type=Path)
args=cli.parse_args()
root=Path(__file__).resolve().parent.parent
dest=(args.out or root/'re-render').resolve()
scene=root/'01_project'/'Passage.blend'
for i,(first,last) in enumerate([(1, 50), (51, 99), (100, 132), (133, 192), (193, 282), (283, 344), (345, 424), (425, 520), (521, 588), (589, 648)],1):
 if args.shot and args.shot!=i:continue
 path=dest/('SH%02d'%i)
 path.mkdir(exist_ok=False,parents=True)
 subprocess.run([args.blender,'-b','--factory-startup','--disable-autoexec',str(scene),'-o',str(path/'PS_####'),'-s',str(first),'-e',str(last),'-a'],check=True)
 assert len(list(path.glob('PS_*.png')))==last-first+1
