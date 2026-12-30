import math,csv,sys
from pathlib import Path
folder=Path(sys.argv[1] if len(sys.argv)>1 else '.')
def read(name):
    with (folder/name).open() as f: return [list(map(float,r)) for r in list(csv.reader(f))[1:]]
a=read('pose.csv')
feet=read('feet.csv')
start=float(sys.argv[2]) if len(sys.argv)>2 else 2.02
rise=.9*math.tan(math.radians(8))
stages=[('flat',-.5,.34,lambda x:0),('ramp',.34,1.24,lambda x:(x-.34)*rise/.9),('landing',1.24,start,lambda x:rise)]
for i in range(4):
    stages.append((f'step {i+1}',start+i*.27,start+(i+1)*.27 if i<3 else start+2.11,lambda x,i=i:rise+.025*(i+1)))
success=True
for name,left,right,level in stages:
    hits=[]
    for j in range(1,13,3):
        times=[r[0] for r in feet if left<=r[j]<right and abs(r[j+1])<.5 and abs(r[j+2]-level(r[j]))<.002]
        hits.append(round(times[0],2) if times else None)
        success &= len(times)>=3
    print(name,'first foot placements FR FL RR RL (s):',hits)
peak=max(abs(r[2]) for r in a)
roll=math.degrees(max(abs(r[4]) for r in a))
drift=math.dist(a[-1][1:3],a[-41][1:3])
print('t, x, y, z:',a[-1][:4],'peak lateral,roll,drift:',peak,roll,drift)
success &= all(feet[-1][j]>start+.81 and abs(feet[-1][j+2]-rise-.1)<.002 for j in range(1,13,3))
success &= peak<.1 and roll<10 and drift<.005 and a[-1][0]>=21
print('PASS' if success else 'CHECK')
sys.exit(0 if success else 1)
