"""PASSAGE / Original effects only. Python 3.10, NumPy and SciPy.
Run python 06_audio/foley.py folder_name to create a new stereo stem and cue sheet.
The two stewards are synchronized, with small differences in sole and heel timing.
"""
from pathlib import Path
import wave,math,json,sys
import numpy as np
from scipy.signal import butter,sosfilt
sr=48000;N=sr*27
dest=Path(sys.argv[1])if len(sys.argv)>1 else Path('fresh-foley')
for n in ('PS-Foley.wav','cues.json'):
 if (dest/n).exists():raise SystemExit('Please choose a new output directory')
dest.mkdir(parents=True,exist_ok=True)
rand=np.random.default_rng(59460837)
mix=np.zeros((N,2),float)
events=[]
def tm(d):return np.arange(round(sr*d))/sr
def air(t,lo,hi):
 q=sosfilt(butter(2,(lo,hi),btype='bandpass',fs=sr,output='sos'),rand.standard_normal(len(t)))
 return q/(np.mean(q*q)**.5+1e-8)
def put(f,label,y,vol,x=0):
 i=round((f-1)*2000);n=min(len(y),N-i)
 assert i>=0 and n>0
 x=float(np.clip(x,-.96,.96))
 mix[i:i+n]+=y[:n,None]*np.sqrt([.5-.486*x,.5+.486*x])*vol
 events.append(dict(frame=round(f,4),sample=i,source=label,linear_gain=round(float(vol),6),pan=round(x,4)))
def scuff(f,label,d,g,x,l=213,h=1741):
 t=tm(d);env=np.sin(np.pi*t/d)**1.87
 n=air(t,l,h)*(.82+.23*air(t,16,48))
 put(f,label,env*n,g,x)
def impact(f,label,d,g,x,bass=120,edge=1363):
 t=tm(d)
 y=air(t,bass*.48,bass*.97)*.92*np.exp(-t*17)+air(t,bass,edge)*np.exp(-t*37)
 y+=air(t,edge,edge*2.15)*np.exp(-t*163)*.53
 put(f,label,y*(1-np.exp(-t*2271))*np.clip((d-t)*160,0,1),g,x)
def vessel(f,label,g,x,shape=1.,fall=1.):
 t=tm(1.2)
 # A hollow utensil with inharmonic modes
 y=np.zeros_like(t)
 for freq,gain,release in [(319,.45,.16),(681,.75,.138),(1283,.71,.43),(1679,.25,.19),(2041,.23,.23),(3177,.32,.31),(5071,.14,.123)]:
  y+=gain*np.cos(np.pi*2*t*freq*shape+rand.uniform(-2,2))*np.exp(-t/(release*fall))
 y+=air(t,3183,5800)*np.exp(-151.7*t)*.51
 put(f,label,y*np.clip(t*2137,0,1)*np.clip((1.2-t)*8,0,1),g,x)
# Deck wash through the galley doors
t=tm(27)
for s in [-1,1]:
 power=.76+.16*np.sin(2.932*t+.7*s)+.13*np.sin(4.122*t+.61*s)
 room=.4*air(t,47,109)+.27*air(t,173,402)+.125*air(t,545,1888)
 put(1,'liner underway',room*power,.0158,s*.87)
# Hinge ticks from the small clock. Never use sampled loops.
for f in range(22,648,24):
 impact(f,'clock escapement',.061,.0058,.19,848,3158)
for a,b,n in [(1,81,5),(128,188,4),(193,283,6),(286,426,7),(431,512,6),(514,568,6)]:
 for j in range(1,2*n+1):
  touch=a+(b-a)*j/(2*n)
  for who in [-1,1]:
   hard=touch<356-who*49
   reflection=math.cos(math.pi*.5*np.clip((touch-193)/90,0,1))*-1+math.sin(math.pi*.5*np.clip((touch-431)/81,0,1))
   pan=who*(.61*reflection+.084*math.sin(.186*touch))
   landing=touch+(.159 if who<0 else -.04)+rand.uniform(-.048,.048)
   g=rand.uniform(.039,.055)*(1. if hard else .75)
   if j%2:g*=.92
   scuff(landing-1.01,'tread',.095,g*.18,pan,567,3465 if hard else 1402)
   impact(landing,'leather heel on tile' if hard else 'soft tread on rug',.172,g,pan,132+27*who,1511 if hard else 826)
   if hard:impact(landing+.683,'toe down',.066,.014,pan,348,1965)
  if j%3==0:
   vessel(touch+.108,'loose ceramic lid',rand.uniform(.008,.015),.123,1.619,.32)
  scuff(max(1,touch-4.94),'sleeves',.174,.0107,pan*.7,954,3033)
# Two distinct impacts with the brass door guards. Rattling lid and answering bell.
for at,power in [(81,1.),(113,.76)]:
 scuff(at-5.48,'forward thrust',.215,.025,-.03,131,655)
 impact(at,'left stop meets brass',.395,.184*power,-.343,137,935)
 impact(at+.095,'right stop meets brass',.37,.159*power,.31,157,1247)
 vessel(at+.103,'bronze contact',.14*power,.136,.76,.83)
 vessel(at+1.84,'galley bell',.063*power,.564,1.55,1.18)
 for k,g in [(4.13,.096),(6.75,.046),(9.38,.028)]:
  vessel(at+k,'porcelain wobble',g*power,rand.uniform(-.35,.35),1.18,.41)
for u,x in [(93,-.36),(119,.18),(139,.591),(161,-.5),(203,.12),(262,-.15),(298,.12),(409,.228),(468,-.53),(535,.37),(566,-.27)]:
 scuff(u,'glove and jacket',.28,.0198,x,563,2243);scuff(u+.41,'heavy shift',.41,.021,-x,60,344)
# Change in room response at the threshold.
for u in [304,405]:
 impact(u+.04,'sill',.216,.064,.05,198,1438)
scuff(577,'lower',.421,.032,.129,76,586)
impact(588,'all feet down',.433,.205,-.011,91,697)
vessel(588.22,'tureen',.14,-.056,.891,.67)
vessel(592.39,'lid lands',.067,.123,1.125,.63)
vessel(595.21,'lid settles',.026,.073,1.26,.47)
scuff(594,'release',.283,.014,-.363,783,3366)
impact(602.221,'spring',.18,.089,.05,451,2679)
scuff(602.531,'clockwork deploy',.638,.043,-.152,1232,5812)
for i in range(33):
 f=rand.uniform(604.3,634.)
 impact(f,'bubbles',rand.uniform(.044,.108),rand.uniform(.009,.032),rand.uniform(-.55,.55),rand.uniform(416,1510),3163)
vessel(621.32,'top star catch',.047,.09,1.592,1.29)
scuff(624.88,'salute',.307,.018,-.28,723,2634)
for sec,g in [(.019,.182),(.034,.105),(.051,.071),(.078,.041),(.12,.024),(.165,.017)]:
 j=round(sec*sr);mix[j:]+=mix[:-j,::-1].copy()*g
mix=sosfilt(butter(2,34,fs=sr,btype='highpass',output='sos'),mix,axis=0)
mix=np.tanh(2.39*mix);mix*=.779/np.max(np.abs(mix))
mix[-15984:]*=np.linspace(1,0,15984)[:,None];mix[:888]*=np.linspace(0,1,888)[:,None]
with wave.open(str(dest/'PS-Foley.wav'),'wb') as f:
 f.setparams((2,2,sr,0,'NONE','not compressed'))
 f.writeframes(np.rint(mix*32767).astype('<i2').tobytes())
(dest/'cues.json').write_text(json.dumps(sorted(events,key=lambda e:e['sample']),indent=2,ensure_ascii=False)+'\n',encoding='utf8')
print(len(events),len(mix),np.max(np.abs(mix)))
