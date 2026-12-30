import math, csv,sys
for filename in sys.argv[1:] or ['pose.csv']:
    with open(filename) as f: a=[list(map(float,row)) for row in list(csv.reader(f))[1:]]
    print(filename)
    for r in a[::40]+a[-1:]:
        print(' '.join(f'{v:.3f}' for v in r[:4]+[math.degrees(x) for x in r[4:]]))
    print('peak y,roll,yaw',max(abs(r[2]) for r in a),*[math.degrees(max(abs(r[i]) for r in a)) for i in (4,6)])
    print('last 2 s drift',math.dist(a[-41][1:3],a[-1][1:3]))
