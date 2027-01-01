import xml.etree.ElementTree as E
import math,os
w=E.parse('../flat.world')
root=w.find('world')
root.find('model/plugin').set('filename','libcombined.so')
root.remove(root.find("model[@name='metre_scale']"))
root.find('gui/camera/pose').text='2.45 -4.62 1.80 0 0.329 1.733'
track=E.SubElement(root,'model',name='ascent')
E.SubElement(track,'static').text='true'
link=E.SubElement(track,'link',name='course')
def box(name,x,y,z,size,pitch,color,solid=True,yaw=0):
    for kind in (['visual','collision'] if solid else ['visual']):
        v=E.SubElement(link,kind,name=name+'_'+kind)
        E.SubElement(v,'pose').text=f'{x} {y} {z} 0 {pitch} {yaw}'
        E.SubElement(E.SubElement(E.SubElement(v,'geometry'),'box'),'size').text=size
        if kind=='visual':
            m=E.SubElement(v,'material')
            for k in ['ambient','diffuse']: E.SubElement(m,k).text=color

# Flat start, four risers, landing, incline and finish deck (metres).
angle=math.radians(8)
rise=.9*math.tan(angle)
top=.10+rise
ink='0.095 0.13 0.19 1'
white='0.98 0.96 0.84 1'
mint='0.20 0.94 0.73 1'
orange=['0.92 0.31 0.09 1','1.0 0.49 0.13 1']
teal='0.035 0.56 0.56 1'
box('start',-.125,0,-.004,'0.95 1.0 .01',0,ink,False)
for i in range(4):
    x=.35+.27*i
    h=.025*(i+1)
    length=.27 if i<3 else .78
    box(f'step{i}',x+length/2,0,h/2,f'{length} 1.0 {h}',0,orange[i%2],True)
    box(f'nose{i}',x+.014,0,h+.001,'.024 1.0 .002',0,white,False)
box('landing',1.685,0,.101,'.51 1.0 .002',0,ink,False)
d=.035
box('ramp',2.39+d*math.sin(angle),0,.10+rise/2-d*math.cos(angle),f'{.9/math.cos(angle)} 1.0 .07',-angle,teal)
box('finish',3.49,0,top/2,f'1.30 1.0 {top}',0,ink)
for side in [-1,1]:
    y=.468*side
    for name,x,z,width in [('launch',-.125,.003,.94),('bridge',1.685,.103,.50),('deck',3.49,top+.002,1.28)]:
        box(name+str(side),x,y,z,f'{width} .018 .001',0,mint,False)
    box('rail'+str(side),2.39,y,.102+rise/2,f'{.9/math.cos(angle)} .018 .001',-angle,white,False)
    for i in range(9):
        box(f'tick{side}_{i}',1.99+.1*i,.41*side,.102+(.05+.1*i)*math.tan(angle),'.014 .074 .001',-angle,white,False)
for i in range(2):
    for j in range(10):
        if (i+j)%2==0:
            box(f'flag{i}_{j}',3.0+.085*i,(j-4.5)*.085,top+.002,'.085 .085 .001',0,white,False)
for i in range(3):
    for side in [-1,1]:
        box(f'arrow{i}_{side}',1.55+.13*i,.047*side,.104,'.15 .026 .001',0,white,False,yaw=-.68*side)
w.write('combined.world')
