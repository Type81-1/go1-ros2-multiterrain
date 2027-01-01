import csv, math
with open('pose.csv') as f:
    rows = [list(map(float,row)) for row in list(csv.reader(f))[1:]]
def sample(t):
    return min(rows, key=lambda row: abs(row[0]-t))
if not rows or rows[-1][0]<10:
    raise SystemExit('Incomplete simulation')
a,b,c,d,e=map(sample,[1,2,8,8.5,10])
print('Standing drift (1-2 s), m:', math.dist(a[1:3],b[1:3]))
print('Walking dx, dy (2-8 s), m:', c[1]-b[1],c[2]-b[2])
print('Stopping drift (8.5-10 s), m:', math.dist(d[1:3],e[1:3]))
print('Minimum base height, m:', min(row[3] for row in rows))
print('Peak absolute roll and pitch, degrees:',*[math.degrees(max(abs(row[i]) for row in rows)) for i in [4,5]])
print('Peak cross-track error, m:',max(abs(row[2]-b[2]) for row in rows if 2<=row[0]<=8))
print('Final heading, degrees:',math.degrees(e[6]))
