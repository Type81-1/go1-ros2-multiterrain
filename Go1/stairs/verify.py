import csv,math
from pathlib import Path
def read(name):
    with open(name+'.csv') as f:
        return [list(map(float,row)) for row in list(csv.reader(f))[1:]]
import sys
a=read(Path(sys.argv[1]).stem if len(sys.argv)>1 else 'feet')
for i in range(4):
    start=.35+.27*i
    end=start+(.27 if i<3 else 1.3)
    level=.025*(i+1)
    print('Step',i+1,'foot placement intervals (s)')
    for j,name in enumerate(('FR','FL','RR','RL')):
        times=[r[0] for r in a if start<=r[1+3*j]<=end and abs(r[2+3*j])<=.5 and abs(r[3+3*j]-level)<.002]
        if times: print(name,min(times),max(times),len(times))
        else: print(name,'missing')
print(a[-1])

